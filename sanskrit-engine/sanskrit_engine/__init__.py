from .sandhi import join, Result, Step, RULES
from .phonology import parse, render
from .nominals import inflect, NominalResult
from .pratyahara import expand
from .verbs import conjugate, VerbResult
__all__ = ["join", "Result", "Step", "RULES", "parse", "render", "inflect", "NominalResult", "expand", "conjugate", "VerbResult"]
from .sandhi import join_tokens
from .input_adapter import tokens_from_text, join_text
__all__ += ["join_tokens", "tokens_from_text", "join_text"]

from .neuter import inflect_neuter
__all__ += ["inflect_neuter"]

from .stop_sandhi import join_stops
__all__ += ["join_stops"]
from .feminine import inflect_ap
__all__ += ["inflect_ap"]

from .native_031 import propose as propose_native_031
from .context_proposals import Context as GrammarContext
__all__ += ["propose_native_031", "GrammarContext"]
from .native_032 import propose as propose_native_032
__all__ += ["propose_native_032"]
from .native_033 import propose as propose_native_033
__all__ += ["propose_native_033"]
from .native_034 import propose as propose_native_034
__all__ += ["propose_native_034"]

from .derivation_coordinator import Coordinator, State as DerivationState, Stage as DerivationStage
__all__ += ["Coordinator", "DerivationState", "DerivationStage"]

from .instruction_plan_039 import InstructionPlan, Use as InstructionUse, Ref as InstructionRef, use as instruction_use
__all__ += ["InstructionPlan", "InstructionUse", "InstructionRef", "instruction_use"]

from .prakriya_040 import (derive as derive_prakriya, NominalRequest, VerbRequest,
                           JunctionRequest, ParticipantRequest, Derivation, GeneratedPlan)
from .history_040 import RuleHistory, Reader, execute_reader
__all__ += ["derive_prakriya", "NominalRequest", "VerbRequest", "JunctionRequest",
            "ParticipantRequest", "Derivation", "GeneratedPlan", "RuleHistory", "Reader", "execute_reader"]

# The expanded entry point retains backwards compatibility with v0.40 requests.
from .advanced_041 import (derive as derive_prakriya, CompoundRequest, KrtRequest,
                          TaddhitaRequest, LakaraRequest, AccentRequest, plan_lakara)
from .history_041 import StateHistory, execute_state_reader
from .selection_041 import discover as discover_rules, select_candidate
__all__ += ["CompoundRequest", "KrtRequest", "TaddhitaRequest", "LakaraRequest", "AccentRequest",
            "plan_lakara", "StateHistory", "execute_state_reader", "discover_rules", "select_candidate"]

# v0.42: source-identified finite derivation and full-inventory compiler.
from .grammar_042 import (RootRef, LexicalTinanta, BasicStem, NominalMember,
                          Primary, Secondary, Samasa, compile_request, FullReferenceEngine)
from .inventory_042 import root_inventory, grammar_inventory
from .lexical_native_042 import derive_lexical
from .autonomous_042 import AutonomousSession, Phase as AutonomousPhase, Qualification, realize_pending_affix
from .advanced_041 import derive as _derive_041
def derive_prakriya(request):
    if isinstance(request,TemporalRequest):return derive_temporal(request)
    if isinstance(request,LexicalTinanta):return derive_tense(request)
    from .nominal_extra_042 import derive_extra
    if ((isinstance(request,KrtRequest) and request.relation=='purpose') or
        (isinstance(request,TaddhitaRequest) and request.relation=='possession') or
        (isinstance(request,CompoundRequest) and request.kind=='tatpurusa' and request.case in ('instrumental','dative','ablative','locative'))):
        return derive_extra(request)
    return _derive_041(request)
__all__ += ["RootRef","LexicalTinanta","BasicStem","NominalMember","Primary","Secondary","Samasa",
            "compile_request","FullReferenceEngine","root_inventory","grammar_inventory","derive_lexical",
            "AutonomousSession","AutonomousPhase","Qualification","realize_pending_affix"]

from .vedic_042 import VedicSequence, derive_vedic
__all__ += ["VedicSequence","derive_vedic"]

from .tense_043 import TemporalContext, TemporalRequest, select_tense, qualify_root, derive_tense, derive_temporal
__all__ += ["TemporalContext","TemporalRequest","select_tense","qualify_root","derive_tense","derive_temporal"]

# Public identity-bound entry point now uses the expanded native tense pipeline.
derive_lexical = derive_tense
from .tense_043 import TensePlan, plan_tense
__all__ += ["TensePlan","plan_tense"]

from .lexical_044 import LexemeEvidence, qualify_lexeme
__all__ += ["LexemeEvidence","qualify_lexeme"]

from .gana_045 import GanaProfile, gana_profile
__all__ += ["GanaProfile","gana_profile"]

from .rigveda_047 import derive_at_verse, vedic_readings
__all__ += ['derive_at_verse', 'vedic_readings']
from .rigveda_047 import LetBase, let_variants, let_paradigm
__all__ += ['LetBase', 'let_variants', 'let_paradigm']
from .accent_050 import ClauseContext, derive_vedic_clause, review_vedic_accent, AccentReview
__all__ += ["ClauseContext","derive_vedic_clause","review_vedic_accent","AccentReview"]
from .concordance_050 import match_vedic_context
from .families_050 import alternatives, derive_alternative
__all__ += ["match_vedic_context","alternatives","derive_alternative"]

from .paradigms_051 import ParadigmCell, lakara_paradigm, derive_vedic_passage
__all__ += ['ParadigmCell', 'lakara_paradigm', 'derive_vedic_passage']
