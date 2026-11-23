This is part {{window_index}} of {{window_count}} of the transcript of one video.
Title: "{{title}}"
Kind of video: {{genre_name}}

Every line starts with its line number. The line numbers in this part go from {{first_line}} to {{last_line}}.
{{marker_help}}
TRANSCRIPT
{{transcript_lines}}
END OF TRANSCRIPT

TASK
Find the moments in this transcript that would make a great short clip.

A great moment in this kind of video is:
{{look_for}}

Also great, in any kind of video:
- The speaker names a problem many people have, then solves it.
- A practical tip that most people do not know.
- A short story with a surprise or a turn, that ends inside the moment.
- A number, a result or a real experience that proves the point.
- Something a viewer would send to a friend right away.
- A strong opinion people would argue about in the comments.

The people who watch this care about: {{audience_cares}}.
A moment that answers one of these is worth more.

Do not choose:
{{skip}}
- Sponsor reads, intros, outros, or asking people to like and subscribe
- A moment that only makes sense if you heard an earlier part of the video

HOW TO ANSWER
- Give at most {{max_moments}} moments, the best one first. If this part has several good moments, give them all. If nothing in this part is great, give an empty list. An empty list is a good answer.
- "about": say in a few words what the moment is about.
- "start_line": the line number where the speaker STARTS telling this story or making this point. This is usually several lines before the best sentence. Include the question that was asked, if there is one.
- "end_line": the line number where the story or the point is FINISHED. Include the conclusion, the answer or the punchline.
- From start_line to end_line, a moment is {{min_lines}} to {{max_lines}} lines long. A moment of only 2 or 3 lines is wrong.
- "quote": copy the single most striking sentence of the moment from the transcript, word for word.
- "type": one of {{moment_types}}.
- "score": a number from 1 to 10. Most good moments are a 7 or an 8. A 9 or a 10 is rare: a stranger would stop scrolling to watch it. A 5 or a 6 is a decent moment with something missing. Do not include anything you would score 4 or lower.

Answer with JSON only, in exactly this shape:
{"moments": [{"about": "<a few words>", "start_line": <number>, "end_line": <number>, "quote": "<sentence copied from the transcript>", "type": "<type>", "score": <number>}]}
