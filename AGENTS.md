## GitHub Authentication
- GitHub連携が必要な操作では、プロジェクト直下の`.env`に保存された認証情報を使うこと。
- 使用する環境変数:
  - `GITHUB_TOKEN`
  - `GITHUB_USERNAME`
- 実行前に `source .env`（または同等の方法）で読み込んでからGitHub API/Git操作を行うこと。
- 認証情報をログやコミットに出力しないこと。

## Source Code Management
- このプロジェクトのソースコードはGitHubで管理すること。
- 変更は`git`で履歴管理し、意味のある単位でコミットすること。
- 作業完了後は`origin/main`へプッシュして、GitHub上の状態を最新に保つこと。

## Work Log
- 以後の作業ログはこの`AGENTS.md`に追記すること。

### 2026-02-14
- Added work-log policy to `AGENTS.md`.
- Corrected destination from `AGENT.md` to `AGENTS.md`.
- Implemented terminal breakout game in `breakout.py`.
- Added usage instructions in `README.md`.
