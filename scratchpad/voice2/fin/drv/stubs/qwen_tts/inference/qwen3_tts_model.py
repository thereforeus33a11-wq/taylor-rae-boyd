from dataclasses import dataclass
from typing import Any, Optional
@dataclass
class VoiceClonePromptItem:
    ref_code: Any
    ref_spk_embedding: Any
    x_vector_only_mode: bool
    icl_mode: bool
    ref_text: Optional[str] = None
