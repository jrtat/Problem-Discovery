import json, sys, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from bench_core.runtime import materialize_workspace, rmtree_force


def test_materialize_workspace_copies_real_files_only(tmp_path):
    src = tmp_path / "src"
    (src / "sub").mkdir(parents=True)
    (src / "a.txt").write_text("alpha", encoding="utf-8")
    (src / "sub" / "b.txt").write_text("beta", encoding="utf-8")
    dst = tmp_path / "dst"
    materialize_workspace(src, dst)
    assert (dst / "a.txt").read_text(encoding="utf-8") == "alpha"
    assert (dst / "sub" / "b.txt").read_text(encoding="utf-8") == "beta"
    assert not any(p.is_symlink() for p in dst.rglob("*"))
    # entries filter copies only named top-level entries
    dst2 = tmp_path / "dst2"
    materialize_workspace(src, dst2, entries=["sub"])
    assert (dst2 / "sub" / "b.txt").exists() and not (dst2 / "a.txt").exists()


def test_materialize_workspace_replaces_existing_workdir_completely(tmp_path):
    src = tmp_path / "src2"
    src.mkdir()
    (src / "only.txt").write_text("x", encoding="utf-8")
    dst = tmp_path / "dst3"
    dst.mkdir()
    (dst / "stale_gold.txt").write_text("must disappear", encoding="utf-8")
    materialize_workspace(src, dst)
    assert not (dst / "stale_gold.txt").exists()
    assert (dst / "only.txt").exists()


def test_rmtree_force_removes_readonly_files(tmp_path):
    d = tmp_path / "ro"
    d.mkdir()
    f = d / "locked.txt"
    f.write_text("x", encoding="utf-8")
    import os, stat
    os.chmod(f, stat.S_IREAD)
    rmtree_force(d)
    assert not d.exists()


if __name__ == "__main__":
    import tempfile
    class T:
        def __init__(self):
            self.root = Path(tempfile.mkdtemp())
        def __truediv__(self, n):
            return self.root / n
    t = T()
    test_materialize_workspace_copies_real_files_only(t)
    print("materialize ok")
    t2 = T()
    test_materialize_workspace_replaces_existing_workdir_completely(t2)
    print("replace ok")
    t3 = T()
    test_rmtree_force_removes_readonly_files(t3)
    print("rmtree ok")
    rmtree_force(t.root); rmtree_force(t2.root); rmtree_force(t3.root)
