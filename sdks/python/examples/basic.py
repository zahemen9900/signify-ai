from signify_ai import Signify

with Signify() as client:
    result = client.text_to_sign.generate(text="Good morning")
    print(result.generation_id, result.duration_seconds, result.pose_format)
