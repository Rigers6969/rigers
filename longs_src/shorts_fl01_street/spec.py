"""The Forgotten Lab Short #1 - mothers gave birth in the street. Scenes from fl01_semmelweis."""
from shortcut import episode
src = episode("fl01_semmelweis")
globals().update(src.look())
SCENES = src.pick(0, 1, 2, 3, 4)
SLUG = "the-forgotten-lab-short-001-birth-in-the-street"
TITLE = "Mothers gave birth in the street to avoid this ward"
HOOK = "They gave birth in the street to avoid this ward"
CHANNEL = "THE FORGOTTEN LAB"
VOICE = "kokoro:bm_george@1.0"
UPLOAD = {"title": "Women Gave Birth in the Street to Avoid This Hospital Ward 🏥 #shorts",
          "description": "Vienna, 1840s. One maternity ward was so deadly that mothers begged not to be taken there. The cure was something you do every day.\n\nFull story on the channel: The Doctor They Locked Away for Saying 'Wash Your Hands'.\n\n#history #semmelweis #medicine #forgottenhistory #shorts",
          "tags": ["semmelweis", "history", "medical history", "wash your hands", "forgotten history", "the forgotten lab"],
          "pinned": "Would you have believed him in 1847? 👇"}
