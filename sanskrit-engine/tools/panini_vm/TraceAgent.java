package khagola.pvm;

import java.io.*;
import java.lang.instrument.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.ProtectionDomain;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import org.objectweb.asm.*;

/** Observe successful apply returns without replacing rule logic or test assertions. */
public final class TraceAgent {
    private static final ThreadLocal<Boolean> busy = ThreadLocal.withInitial(() -> false);
    private static final Set<String> seen = ConcurrentHashMap.newKeySet();
    private static final Map<Class<?>,Set<String>> tests = new ConcurrentHashMap<>();
    private static final StackWalker walker = StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    private static Path out;
    private static Set<String> targets = Set.of();

    public static void premain(String path, Instrumentation inst) throws IOException {
        out = Path.of(path);
        String targetPath=System.getenv("KHAGOLA_PVM_TARGETS");
        if(targetPath!=null) targets=Set.copyOf(Files.readAllLines(Path.of(targetPath)));
        inst.addTransformer(new ClassFileTransformer() {
            @Override public byte[] transform(Module module,ClassLoader loader,String name,Class<?> redef,
                                              ProtectionDomain domain,byte[] data) {
                if (name==null || !name.startsWith("dev/panini/ashtadhyayi/") || name.contains("$")) return null;
                ClassReader reader = new ClassReader(data);
                ClassWriter writer = new ClassWriter(reader,ClassWriter.COMPUTE_MAXS);
                reader.accept(new ClassVisitor(Opcodes.ASM9,writer) {
                    @Override public MethodVisitor visitMethod(int access,String method,String desc,String signature,String[] exceptions) {
                        MethodVisitor m=super.visitMethod(access,method,desc,signature,exceptions);
                        if (!method.equals("apply") || (access&(Opcodes.ACC_STATIC|Opcodes.ACC_BRIDGE|Opcodes.ACC_ABSTRACT|Opcodes.ACC_SYNTHETIC))!=0 ||
                            org.objectweb.asm.Type.getArgumentTypes(desc).length!=1 ||
                            org.objectweb.asm.Type.getArgumentTypes(desc)[0].getSort()!=org.objectweb.asm.Type.OBJECT ||
                            org.objectweb.asm.Type.getReturnType(desc).getSort()!=org.objectweb.asm.Type.OBJECT) return m;
                        return new MethodVisitor(Opcodes.ASM9,m) {
                            @Override public void visitInsn(int opcode) {
                                if(opcode==Opcodes.ARETURN) {
                                    // Preserve returned object on stack. Callback consumes only duplicate.
                                    super.visitInsn(Opcodes.DUP);
                                    super.visitVarInsn(Opcodes.ALOAD,0);
                                    super.visitVarInsn(Opcodes.ALOAD,1);
                                    super.visitMethodInsn(Opcodes.INVOKESTATIC,"khagola/pvm/TraceAgent","record",
                                        "(Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)V",false);
                                }
                                super.visitInsn(opcode);
                            }
                        };
                    }
                },0);
                return writer.toByteArray();
            }
        });
    }
    private static Object get(Object x,String method) {
        if(x==null)return null;
        try{return x.getClass().getMethod(method).invoke(x);} catch(ReflectiveOperationException e){return null;}
    }
    private static String scalar(Object o) {
        if(o==null)return "";
        if(o instanceof Collection<?> c) {
            List<String> v=c.stream().map(TraceAgent::scalar).toList();
            if(o instanceof Set<?>)v=v.stream().sorted().toList();
            return "["+String.join(",",v)+"]";
        }
        if(o instanceof Map<?,?> m) return "{"+String.join(",",m.entrySet().stream()
            .map(e->scalar(e.getKey())+"="+scalar(e.getValue())).sorted().toList())+"}";
        return o.toString().replaceAll("@[0-9a-fA-F]{4,16}\\b","@instance");
    }
    private static String fields(Object x,String... names) {
        List<String> vals=new ArrayList<>();
        for(String name:names) {
            Object value=get(x,name);
            if(value!=null) vals.add(name+"="+scalar(value));
        }
        return String.join(";",vals);
    }
    private static String term(Object t) {
        return fields(t,"getId","getSurface","getKind","getLopa","getLopaType","getItDesignations",
            "getDeferredItDesignations","getItProcessingPhase","getPratyaya","getDhatu","getSamjnas",
            "getLinga","getVibhakti","getVacana","getNipata","getVarnaTokens","getPendingBaseComposition");
    }
    private static String terms(Object x) {
        if(x instanceof Collection<?> c)return "["+String.join("|",c.stream().map(TraceAgent::term).toList())+"]";
        return "";
    }
    private static String state(Object s) {
        return fields(s,"getSurface","getSamjnas","getBlockedSutras","getBlockedOperations",
            "getBoundaryRuleBlocks","getSvaraAssignments","getSvaraNimittas","getSubstitutions",
            "getVarnaComparisons","getHalantyamExemptTermIds")
            +";terms="+terms(get(s,"getTerms"))+";dropped="+terms(get(s,"getDroppedTerms"));
    }
    private static String typedContext(Object ctx) {
        return ctx.getClass().getSimpleName()+";"+fields(ctx,"getKaraka","getDhatu","getParticipant",
            "getPrayoga","getAbhihita","getMorphologicalCandidates","getRegister","getMembers",
            "getSamasaType","getGoverningKrt","getGoverningKrtExpressedRoles","getCandidates",
            "getPadas","getPurvaPada","getUttaraPada","getOutputLinga","getOutputVacana",
            "getSemanticRelations","getStrictSemantics","getAllParticipants","getBaseDhatu",
            "getGoverningKrtOccurrenceId","getGoverningKrtGenitiveEligibility");
    }
    private static Set<String> testNames(Class<?> c) {
        Set<String> n=new HashSet<>();
        for(Method m:c.getDeclaredMethods()) for(var a:m.getDeclaredAnnotations()) {
            String type=a.annotationType().getName();
            if(type.equals("org.junit.jupiter.api.Test")||type.equals("org.junit.jupiter.params.ParameterizedTest")||
               type.equals("org.junit.Test")||type.equals("org.junit.jupiter.api.RepeatedTest")) n.add(m.getName());
        }
        return n;
    }
    private static String test() {
        return walker.walk(frames->frames.filter(f->f.getClassName().startsWith("dev.panini.") &&
            f.getClassName().contains("Test") && tests.computeIfAbsent(f.getDeclaringClass(),TraceAgent::testNames)
            .contains(f.getMethodName())).map(f->f.getClassName()+"#"+f.getMethodName()).findFirst().orElse(""));
    }
    private static boolean matched(Object rule,Object ctx) throws ReflectiveOperationException {
        for(Method m:rule.getClass().getMethods()) {
            if(m.getName().equals("matches")&&!m.isBridge()&&m.getParameterCount()==1&&
               m.getParameterTypes()[0].isAssignableFrom(ctx.getClass())) return Boolean.TRUE.equals(m.invoke(rule,ctx));
        }
        return false;
    }
    private static String b64(String s){return Base64.getEncoder().encodeToString(s.getBytes(StandardCharsets.UTF_8));}
    public static void record(Object result,Object rule,Object ctx) {
        if(busy.get()||result==null||ctx==null)return;
        busy.set(true);
        try {
            String rid=scalar(get(rule,"getNumber"));
            if(!rid.matches("[1-8]\\.[1-4]\\.[0-9]+"))return;
            if(!targets.isEmpty()&&!targets.contains(rid))return;
            String test=test();
            String key=rid+"\t"+test;
            if(test.isEmpty()||seen.contains(key)||!matched(rule,ctx))return;
            String type=result.getClass().getName(), before, after;
            if(type.equals("dev.panini.derivation.DerivationChange")) {
                if(!Boolean.TRUE.equals(get(result,"getApplied")))return;
                before=state(ctx);after=state(get(result,"getState"));
                // Active heading flags alone, trace IDs and stage-only changes do not count.
                if(before.equals(after))return;
            } else if(type.equals("dev.panini.analysis.KarakaRuleResult$Assigned")) {
                before=typedContext(ctx);
                after=fields(result,"getKaraka","getAdditionalDesignations","getCoexistingKarakas");
            } else if(type.equals("dev.panini.analysis.VibhaktiRuleResult$Assigned")) {
                before=typedContext(ctx);after=fields(result,"getVibhakti");
            } else if(type.equals("dev.panini.analysis.SamasaRuleResult$Formed")) {
                before=typedContext(ctx);
                after=fields(result,"getCompoundStem","getMemberEdits","getSamasantaSuffix","getSamasantaAffix","getWholeStemOverride");
                if(scalar(get(result,"getCompoundStem")).isEmpty()&&scalar(get(result,"getMemberEdits")).equals("{}"))return;
            } else return;
            if(after.isEmpty())return;
            String row=rid+"\t"+b64(scalar(get(rule,"getText")))+"\t"+b64(test)+"\t"+
                b64(type)+"\t"+b64(before)+"\t"+b64(after)+"\n";
            if(seen.add(key)) synchronized(TraceAgent.class) {
                Files.writeString(out,row,StandardCharsets.UTF_8,StandardOpenOption.CREATE,StandardOpenOption.APPEND);
            }
        } catch(Throwable ignored) {
            // Instrumentation does not change test result. Unobserved results cannot count.
        } finally {busy.set(false);}
    }
}
