package khagola.pvm;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.junit.platform.engine.TestExecutionResult;
import org.junit.platform.engine.support.descriptor.MethodSource;
import org.junit.platform.engine.discovery.DiscoverySelectors;
import org.junit.platform.launcher.*;
import org.junit.platform.launcher.core.*;
import org.junit.platform.launcher.listeners.SummaryGeneratingListener;

public final class LauncherMain {
    public static void main(String[] args) throws IOException {
        if(args.length<2 || args.length>3) throw new IllegalArgumentException("test class root, status output, optional class list");
        Path status=Path.of(args[1]);
        Files.deleteIfExists(status);
        var builder=LauncherDiscoveryRequestBuilder.request();
        if(args.length==3) builder.selectors(Files.readAllLines(Path.of(args[2])).stream().filter(s->!s.isBlank()).map(DiscoverySelectors::selectClass).toList());
        else builder.selectors(DiscoverySelectors.selectClasspathRoots(Set.of(Path.of(args[0]))));
        var req=builder.configurationParameter("junit.jupiter.execution.parallel.enabled","false").build();
        var launcher=LauncherFactory.create();
        var summary=new SummaryGeneratingListener();
        launcher.registerTestExecutionListeners(summary,new TestExecutionListener(){
            @Override public void executionFinished(TestIdentifier id, TestExecutionResult result){
                if (id.isTest()&&id.getSource().orElse(null) instanceof MethodSource m) {
                    try {
                        Files.writeString(status,m.getClassName()+"#"+m.getMethodName()+"\t"+result.getStatus()+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);
                    } catch(IOException e){throw new UncheckedIOException(e);}
                }
            }
        });
        launcher.execute(req);
        summary.getSummary().printTo(new PrintWriter(System.err,true));
        summary.getSummary().printFailuresTo(new PrintWriter(System.err,true));
    }
}
