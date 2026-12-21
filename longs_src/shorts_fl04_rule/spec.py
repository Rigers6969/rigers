"""The Forgotten Lab Short #4 - the handwashing rule. Scenes 31, 33, 34 of fl01_semmelweis."""
from shortcut import episode
src = episode("fl01_semmelweis")
globals().update(src.look())
SCENES = src.pick(31, 33, 34)
SLUG = "the-forgotten-lab-short-004-the-rule"
TITLE = "One simple rule saved thousands of mothers"
HOOK = "One simple rule saved thousands of mothers"
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.0"
UPLOAD = {"title": "One Simple Rule Saved Thousands of Mothers 🧼 #shorts",
          "description": "Vienna, May 1847. One doctor made everyone wash their hands. The death rate collapsed.\n\nFull story on the channel: The Doctor They Locked Away for Saying 'Wash Your Hands'.\n\n#history #semmelweis #medicine #forgottenhistory #shorts",
          "tags": ["semmelweis", "handwashing", "medical history", "history", "the forgotten lab"],
          "pinned": "Something we teach small children was once a crazy idea. 🧼👇"}
