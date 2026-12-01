# ラズパイ400で作る3地点巡回ロボット

初日は端末に表示されたロボットを動かし、障害物から何cm手前で止まるかをPythonで変えます。最後は、空のワークスペースから自分の巡回ロボットを組み立て、データを見て故障を直せるようになるのが目標です。

## 初めてセットアップする

対象は Ubuntu 24.04・arm64 のラズパイです。[Pixiの公式手順](https://pixi.sh/latest/installation/)で Pixi を入れてから、次を実行します。教材は `~/ros2-study` にクローンした前提で進みます。

```bash
git clone https://github.com/ko-ku-10/ros2_study.git "$HOME/ros2-study"
cd ~/ros2-study
pixi install --locked
pixi run build
```

## ここから始める

セットアップが済んだら、端末からデモを起動します。

```bash
cd ~/ros2-study
pixi run demo
```

部屋とロボットの位置が表示されます。末尾に `Route complete.` が出たら `Ctrl+C` で終了します。次に [第1週の初回60分](docs/01-first-run.md) を開いてください。日本語を表示できる端末では `less docs/01-first-run.md` でも読めます。読み終わったら `q` で閉じます。

ラズパイ本体の文字コンソールでは、地図の下に英語で数値と状態を表示します。`tmux` などでも英語表示にするには、`PATROL_ASCII=1 pixi run demo` を使います。

| コマンド | 使う場面 |
|---|---|
| `pixi run demo` | 3地点を順に回って出発点に戻る |
| `pixi run demo-obstacle` | 障害物を置いたコースで動かす |
| `pixi run build` | パッケージの構成やAction定義を変えたときにビルドする |
| `pixi run check` | 環境と動作をまとめて確認する。約1〜2分かかる |

## 10週間の教科書

週3回、1回45〜60分が目安です。3回の流れは「動かして観察する」「自分で作る」「テストして説明する」です。各週末の合格条件を満たしたら先に進みます。

| 週 | 教科書 | 手元に残るもの |
|---|---|---|
| 1 | [初回60分と観察のしかた](docs/01-first-run.md) | 停止位置の比較とノードの接続図 |
| 2 | [送る・受け取るノードを書く](docs/02-topics.md) | Pythonノード2本とROS 2パッケージ |
| 3 | [速度を決め、途絶で止める](docs/03-control.md) | 制御関数、停止制御ノード、テスト |
| 4 | [launch・設定・サービス](docs/04-launch.md) | 起動ファイル、YAML、リセットサービス |
| 5 | [わざと壊して原因を調べる](docs/05-debugging.md) | 走行記録と故障の調査メモ |
| 6 | [座標とロボットの形](docs/06-frames.md) | 車体とセンサーのURDF |
| 7 | [中断できる移動指示を作る](docs/07-actions.md) | Action定義、サーバー、クライアント |
| 8 | [自分のルートを巡回させる](docs/08-patrol.md) | 3地点を回る巡回ノード |
| 9 | [記録した距離をロボットに渡す](docs/09-hardware-data.md) | 距離CSVと再生ノード |
| 10 | [最終課題を一から組み立てる](docs/10-final.md) | 自作ロボット一式と再現手順 |

[練習素材](exercises/)は、手を動かすときの出発点です。[ヒントと解答](solutions/README.md)は、観察した結果を一度書いてから開いてください。学習記録には [ノートのひな形](exercises/learning-notes.md) を使えます。

## 学習環境の開き方

ROS 2 Jazzy、Python 3.14、`colcon` と依存関係は、このディレクトリのPixi環境に入ります。教材で `ros2` コマンドを直接使うときは、次の手順で環境を開きます。

```bash
cd ~/ros2-study
pixi shell
source install/local_setup.bash
printenv ROS_DISTRO
ros2 pkg prefix patrol_lab
```

`jazzy` と、このワークスペース内のパッケージの場所が表示されます。`exit` でPixiのシェルを閉じます。新しい端末を開いたときは同じ手順を行います。`pixi run demo` などのコマンドは、この読み込みを自動で行います。ROSの通信はこのラズパイの中だけで行われます。

`pixi` が見つからないシェルでは `~/.local/bin/pixi shell` を使います。初回インストールと別のラズパイへの再現にはインターネット接続が必要です。このラズパイでは、環境が入ったあとに教科書とサンプルをオフラインで使えます。

## モデルの約束

- 部屋は5 m × 4 m、原点は左下。座標はメートルで、右が +x、上が +y です。最初の位置は `(0.5, 0.5)`、初期方向は +x です。
- `>` `^` `<` `v` はロボットと向き、`X` は目的地、`#` は障害物です。座標と距離の数値は地図の下に出ます。
- 距離と位置は毎秒10回。車体を1点として平面上の位置を計算し、センサーは前方1方向の距離を測ります。障害物用の地図には中心 `(1.6, 0.5)`、半径15 cmの障害物があります。
- 手持ちの部品は、第9週で測定値を取り込むところから始めます。教科書に付属するCSVでも第9週を実習できます。

ROS 2 Jazzyの追加資料は [公式チュートリアル](https://docs.ros.org/en/jazzy/Tutorials.html) にあります。環境の再現方法は [RoboStackの導入資料](https://robostack.github.io/GettingStarted.html) を参照できます。

## 変更を提案する

誤字の修正、手順の改善、自作ルートの追加などは、作業ブランチから `main` にプルリクエストを送れます。初めての人は [参加ガイド](CONTRIBUTING.md) を参照してください。コードと教材は [Apache-2.0](LICENSE) で利用できます。
