#!/usr/bin/env python3
"""
计算 Skill 的唯一指纹

用法:
    python calc_fingerprint.py <skill目录路径>

指纹计算方法:
    1. 收集目录下所有 .md 文件和代码文件（排除 _meta.json）
    2. 按文件名排序（Unicode 编码顺序）
    3. 对每个文件计算 sha256
    4. 拼接所有哈希值
    5. 对拼接结果再计算 sha256，得到最终指纹
"""

import os
import sys
import hashlib
from pathlib import Path


def calculate_skill_fingerprint(skill_dir: str) -> str:
    """计算 skill 的唯一指纹"""
    skill_path = Path(skill_dir)
    
    if not skill_path.exists():
        raise FileNotFoundError(f"目录不存在: {skill_dir}")
    
    # 收集所有文件（排除目录和 _meta.json）
    files = []
    for root, dirs, filenames in os.walk(skill_path):
        for filename in filenames:
            if filename == '_meta.json':
                continue
            filepath = Path(root) / filename
            files.append(filepath)
    
    # 按文件名排序（Unicode 编码顺序）
    files.sort(key=lambda x: x.name)
    
    # 计算每个文件的 sha256 并拼接
    hash_chain = ""
    file_hashes = []
    
    for f in files:
        with open(f, 'rb') as fp:
            file_hash = hashlib.sha256(fp.read()).hexdigest()
            hash_chain += file_hash
            # 相对路径用于显示
            rel_path = f.relative_to(skill_path)
            file_hashes.append((rel_path, file_hash))
    
    # 对拼接后的哈希链再计算一次 sha256
    final_fingerprint = hashlib.sha256(hash_chain.encode()).hexdigest()
    
    return final_fingerprint, file_hashes


def main():
    if len(sys.argv) < 2:
        print("用法: python calc_fingerprint.py <skill目录路径>")
        sys.exit(1)
    
    skill_dir = sys.argv[1]
    
    try:
        fingerprint, file_hashes = calculate_skill_fingerprint(skill_dir)
        
        print("=" * 60)
        print(f"技能目录: {skill_dir}")
        print("=" * 60)
        print("\n文件哈希列表（按文件名排序）:")
        for rel_path, file_hash in file_hashes:
            print(f"  {rel_path}: {file_hash[:16]}...")
        
        print("\n" + "=" * 60)
        print(f"最终指纹: {fingerprint}")
        print("=" * 60)
        
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
