# 教材の改善に参加する

誤字の修正、動かし方の改善、自作ルートの例などを、プルリクエストで提案できます。最初の提案は、一つの手順や一つの不具合に絞ると確認しやすくなります。

## フォークと作業ブランチ

1. [GitHubのリポジトリ](https://github.com/ko-ku-10/ros2_study) で **Fork** を押し、自分のアカウントにコピーを作ります。
2. 自分のフォークをクローンします。`YOUR_GITHUB_NAME` は自分のGitHubユーザー名に置き換えてください。`~/ros2-study` に作業コピーがある場合は、そのコピーに自分のフォークをリモートとして追加できます。

   ```bash
   git clone https://github.com/YOUR_GITHUB_NAME/ros2_study.git "$HOME/ros2-study"
   cd ~/ros2-study
   git switch -c docs/fix-first-run
   ```

3. ファイルを変更します。コードを変更した場合は `pixi run build` と `pixi run check` を実行します。手順を変更した場合は、その手順を実際に試し、結果を控えます。
4. `git diff` で確認し、変更したファイルを指定してコミットします。

   ```bash
   git add docs/01-first-run.md
   git commit -m "Clarify first-run instructions"
   git push -u origin docs/fix-first-run
   ```

5. 自分のフォークのブランチから `ko-ku-10/ros2_study` の `main` へプルリクエストを開きます。変えた内容、理由、確かめたことを書いてください。

名前を変えたブランチで次の提案も作れます。レビューで修正が必要になったら、同じブランチに追加でコミットしてプッシュします。 [GitHubのフォーク手順](https://docs.github.com/en/pull-requests/how-tos/work-with-forks/fork-a-repo)

## リポジトリ内で作業する場合

このリポジトリへの書き込み権限がある人は、手元の `main` を `git pull --ff-only` で更新してから作業ブランチを作り、そのブランチを `origin` にプッシュして `main` へのプルリクエストを開きます。
