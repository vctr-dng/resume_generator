import os
import shutil
import subprocess

from pathlib import Path

from resume_generator.constants import DATA_DIR


def compile_pdf(tex_path: Path, build_dir: Path, latex_cmd: str = "lualatex") -> Path:
    if shutil.which(latex_cmd) is None:
        raise RuntimeError(
            f"{latex_cmd!r} was not found on PATH. Install a LaTeX distribution providing it (e.g. TeX Live) or pass a different --latex engine."
        )

    build_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    texinputs = f"{tex_path.parent}//:{DATA_DIR}//:"
    env["TEXINPUTS"] = texinputs + env.get("TEXINPUTS", "")

    log_path = build_dir / f"{tex_path.stem}.log"
    try:
        for _ in range(2):  # two passes so cross-references and page totals settle
            subprocess.run(
                [
                    latex_cmd,
                    "-interaction=nonstopmode",
                    "-halt-on-error",
                    f"-output-directory={build_dir}",
                    str(tex_path),
                ],
                check=True,
                env=env,
            )
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"{latex_cmd} failed to compile {tex_path.name}; see {log_path} for details."
        ) from error

    return build_dir / f"{tex_path.stem}.pdf"
