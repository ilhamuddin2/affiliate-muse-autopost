import subprocess
from pathlib import Path

DEFAULT_FONT = "C:/Windows/Fonts/arial.ttf"

def build_vertical_clip(
    input_video: str,
    output_video: str,
    top_text: str = "",
    font_path: str = DEFAULT_FONT,
) -> str:
    Path(output_video).parent.mkdir(parents=True, exist_ok=True)

    vf_filters = [
        "scale=1080:1920:force_original_aspect_ratio=increase",
        "crop=1080:1920",
    ]

    if top_text:
        safe_text = top_text.replace(":", "\\:").replace("'", "")
        safe_font = font_path.replace("\\", "/").replace(":", "\\:")
        vf_filters.append(
            f"drawtext=fontfile='{safe_font}':text='{safe_text}':"
            f"fontcolor=white:fontsize=42:box=1:boxcolor=black@0.6:boxborderw=12:"
            f"x=(w-text_w)/2:y=160"
        )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_video,
        "-vf", ",".join(vf_filters),
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        output_video,
    ]
    subprocess.run(cmd, check=True)
    return output_video