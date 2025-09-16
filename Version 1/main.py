import time
import git
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# === CONFIG ===
LOCAL_REPO_PATH = r"C:\path\to\your\project"   # change this
REMOTE_NAME = "origin"
BRANCH_NAME = "main"  # or "master"


class GitSyncHandler(FileSystemEventHandler):
    def __init__(self, repo):
        self.repo = repo
        self.last_sync_time = 0

    def on_any_event(self, event):
        if time.time() - self.last_sync_time < 5:
            return
        self.last_sync_time = time.time()

        try:
            print("\n📌 Change detected, syncing with GitHub...")

            # Pull latest
            self.repo.remotes[REMOTE_NAME].pull(BRANCH_NAME)

            # Stage all
            self.repo.git.add(all=True)

            # Commit if changes
            if self.repo.is_dirty(untracked_files=True):
                self.repo.index.commit("Auto-sync commit")
                self.repo.remotes[REMOTE_NAME].push(BRANCH_NAME)
                print("✅ Changes committed & pushed.")
            else:
                print("✅ No changes to commit.")
        except Exception as e:
            print("❌ Sync error:", e)


def start_watcher():
    if not os.path.exists(LOCAL_REPO_PATH):
        print(f"Error: path {LOCAL_REPO_PATH} does not exist")
        return

    repo = git.Repo(LOCAL_REPO_PATH)
    handler = GitSyncHandler(repo)
    observer = Observer()
    observer.schedule(handler, LOCAL_REPO_PATH, recursive=True)
    observer.start()

    print(f"👀 Watching {LOCAL_REPO_PATH} for changes... Press CTRL+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    start_watcher()
