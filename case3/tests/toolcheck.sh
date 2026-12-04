#!/bin/bash
# 检查 forensics 常用工具是否在镜像里
for t in binwalk exiftool steghide foremost 7z unzip sqlite3 xxd strings file \
         fls icat mmls fsstat tsk_recover ewfmount ewfinfo blkid \
         volatility3 python3 curl nc sudo gcc; do
  p="$(command -v "$t" 2>/dev/null)"
  if [ -n "$p" ]; then printf '%-12s %s\n' "$t" "$p"; else printf '%-12s MISSING\n' "$t"; fi
done
echo "--- python 包 ---"
python3 -c "import chepy, angr, pwn; print('chepy/angr/pwntools ok')" 2>&1 | tail -1
echo "--- 版本 ---"
python3 --version; file --version | head -1