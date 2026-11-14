VIDEO
Title: {{title}}
Channel: {{channel}}
Description: {{description}}
Filmed as: {{format_name}}
{{niche_line}}
What is said, in samples from different parts of the video:
{{samples}}

GENRES
{{genre_options}}

RULES
- Choose by what the audience comes for: the topic and the feeling. How the video is filmed does not matter here.
- Judge mostly by the samples of what is said. A title can mislead.
- If two genres fit, put the better one in "genre" and the other in "second_genre". Otherwise "second_genre" is "none".
- If nothing fits, answer "{{fallback_genre}}".

Answer with JSON only, in exactly this shape:
{"reason": "<one short sentence>", "genre": "<one id from the list>", "second_genre": "<another id from the list, or none>", "confidence": "high" or "medium" or "low"}
