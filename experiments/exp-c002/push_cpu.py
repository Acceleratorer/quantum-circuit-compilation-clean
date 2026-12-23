"""Push one private Kaggle CPU kernel per shape: push_cpu.py <staging_dir> R,B,C,init ..."""
import json, re, subprocess, sys
from pathlib import Path

source = (Path(__file__).parent / "shape_scan.py").read_text(encoding="utf-8")
for spec in sys.argv[2:]:
    r, b, c, kind = spec.split(",")
    slug = f"qcc-exp-c002-cpu-{r}x{b}x{c}-{kind}"
    text = re.sub(r"QUEUES = \[.*?\n\]\n", f'QUEUES = [[({r}, {b}, {c}, "{kind}")]]\n', source, count=1, flags=re.S)
    text = re.sub(r"FIT_S, QUANT_S = \d+, \d+ ", "FIT_S, QUANT_S = 3600, 1500 ", text, count=1)
    assert slug and text.count("QUEUES = [[(") == 1 and "3600, 1500" in text
    folder = Path(sys.argv[1]) / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "shape_scan.py").write_text(text, encoding="utf-8", newline="\n")
    (folder / "kernel-metadata.json").write_text(json.dumps(dict(
        id=f"accelra/{slug}", title=slug.replace("-", " "), code_file="shape_scan.py", language="python",
        kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=False, enable_internet=False,
        dataset_sources=["accelra/qcc-exp-c001-inputs"], kernel_sources=[], model_sources=[],
        competition_sources=["google-verifiable-quantum-circuit-compilation"])))
    done = subprocess.run(["kaggle", "kernels", "push", "-p", str(folder)], capture_output=True, text=True)
    print(slug, (done.stdout + done.stderr).strip().splitlines()[-1])
