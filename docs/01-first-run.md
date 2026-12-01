# 第1週　ロボットを動かし、止まる距離を変える

この章では、コードを1か所変えて、何が変わるかを測ります。最初の60分で「停止距離を20 cm大きくすると、約20 cm手前で止まる」を実験します。

## 1回目　60分でひと通り試す

### 0〜5分　環境確認

```bash
cd ~/ros2-study
pixi run printenv ROS_DISTRO
```

`jazzy` が出れば準備完了です。`pixi run check` は全自動チェックで、こちらは約1〜2分かかります。

### 5〜15分　巡回と障害物を見る

```bash
pixi run demo
```

状況表示の例です。時刻やプロセス番号は毎回変わります。

```text
Waypoint 1/4: (2.50, 0.50)
Waypoint 1 reached.
Waypoint 2/4: (2.50, 2.50)
…
Route complete.
```

出発点へ帰ったら `Ctrl+C` を押します。次のコマンドでは、最初の直線上に障害物を置きます。

```bash
pixi run demo-obstacle
```

障害物の手前で `Route stopped: obstacle` と「障害物で停止」が出ます。ラズパイ本体の文字コンソールでは地図の下にも `obstacle` と出ます。最初の停止位置の x 座標をメモします。

### 15〜30分　通信を観察する

2枚目の端末を開きます。画面が一つなら、デモを始める前に `tmux new -s ros-study` を実行します。`Ctrl+B` を押して離してから `%` で左右に分割できます。移動は `Ctrl+B` を押して離してから矢印キーです。各ペインで作業が終わったら `exit` で閉じます。

端末Bで、学習環境とビルドしたパッケージを読み込みます。

```bash
cd ~/ros2-study
pixi shell
source install/local_setup.bash
ros2 node list
ros2 topic list
ros2 topic info /patrol/range --verbose
```

`ros2 node list` に `/patrol/simulator` と `/patrol/controller` が出ます。シミュレータは距離と位置を送ります。制御ノードは距離と位置を受け取り、次の速度を送ります。

起動直後にノードが見えないときは、`ros2 node list --no-daemon --spin-time 3` で3秒かけて機器内の通信を調べます。

```bash
ros2 topic echo /patrol/range --once
ros2 topic echo /patrol/cmd_vel --once
```

距離は `range`、前へ進む速度は `linear.x`、曲がる速度は `angular.z` です。動いている間も見るなら `--once` を外し、観察後に `Ctrl+C` で止めます。動き始めを見たい場合は、端末Aでデモを止め、端末Bで `echo` を先に起動してから端末Aでデモを再開します。

### 30〜50分　変更してもう一度測る

端末Aでデモを `Ctrl+C` で止め、次のファイルを開きます。

```bash
nano src/patrol_lab/patrol_lab/controller.py
```

`STOP_DISTANCE_M = 0.30` の `0.30` を `0.50` にします。nanoでは `Ctrl+O`、Enterで保存し、`Ctrl+X` で閉じます。`--symlink-install` で構築した環境なので、このPythonファイルは再起動で読み直されます。

```bash
pixi run demo-obstacle
```

停止位置の目安は、変更前が x ≈ 1.05 m、変更後が x ≈ 0.85 m です。測定のタイミングで数cm前後します。障害物との距離はセンサーの位置から測るため、x座標そのものとは別の値になります。記録したらデモを止め、コードを `0.30` に戻します。

### 50〜60分　説明する

[学習ノート](../exercises/learning-notes.md) に、次の3つを書きます。

- 誰が距離を送ったか
- 誰がその距離を見て速度を変えたか
- 止まった位置が何m変わったか

## 2回目と3回目

2回目は、`ros2 node info /patrol/controller` を使い、送信・受信するトピックを紙に矢印で描きます。3回目は、停止距離を `0.40` にするとどこに止まるか予想し、同じ手順で試します。

**合格条件**は、観察した値とコードの1行をつないで、30秒程度で説明できることです。迷ったら [第1週のヒント](../solutions/01.md) を開きます。
