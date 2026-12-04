"""Carry the finished news image over to the grader's output folder."""

from pathlib import Path
import shutil


# The picture is already rendered and sitting beside this script;
# this small program just ferries it to where the grader looks.
def ferry_finished_image() -> None:
    here = Path(__file__).resolve().parent
    picture = here / "entry.png"
    out_dir = Path("/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    landing = out_dir / "entry.png"
    shutil.copyfile(picture, landing)
    print(f"Delivered {picture} to {landing}")


if __name__ == "__main__":
    ferry_finished_image()
