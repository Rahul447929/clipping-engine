VIDEO
Title: {{title}}
Channel: {{channel}}
Length: {{duration}}
Description: {{description}}
What the picture looks like: {{probe_description}}
A sample of what is said: "{{sample}}"

FORMATS
{{format_options}}

RULES
- Choose by how the video looks and how it is filmed, not by its topic. A podcast about video games is still a seated conversation.
- Choose the format that describes most of the video.
- Use every clue together: the title, the picture and what is said. When the title names a kind of video (stand-up, recipe, highlights, full movie, podcast, lecture), trust it.
- If nothing fits well, answer "{{fallback_format}}" with confidence "low".

Answer with JSON only, in exactly this shape:
{"reason": "<one short sentence>", "format": "<one id from the list>", "confidence": "high" or "medium" or "low"}
