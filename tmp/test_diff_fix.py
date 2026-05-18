from pathlib import Path
import sys
import os

# Add backend to path to import diff_editor
sys.path.append(str(Path(r'f:\新建文件夹 (2)\backend').resolve()))
sys.path.append(str(Path(r'f:\新建文件夹 (2)\backend\code_agent').resolve()))

from diff_editor import apply_operations, PatchOperation

def test_full_rewrite():
    workspace = Path('./test_workspace').resolve()
    workspace.mkdir(exist_ok=True)
    snapshot_dir = workspace / 'snapshots'
    
    test_file = workspace / 'test.txt'
    test_file.write_text("Line 1\nLine 2\nLine 3", encoding='utf-8')
    
    # Operation to rewrite whole file
    ops = [
        PatchOperation(
            file_path='test.txt',
            start_line=1,
            end_line=-1,
            new_text="New Content"
        )
    ]
    
    print("Testing full rewrite (1 to -1)...")
    results, snapshot = apply_operations(workspace, ops, snapshot_dir)
    
    final_content = test_file.read_text(encoding='utf-8')
    print(f"Final Content:\n'{final_content}'")
    
    if final_content == "New Content":
        print("SUCCESS: Full rewrite worked correctly.")
    else:
        print("FAILURE: Content not matching.")

    # Cleanup
    import shutil
    shutil.rmtree(workspace)

if __name__ == '__main__':
    test_full_rewrite()
