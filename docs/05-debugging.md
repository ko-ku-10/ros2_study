# 第5週　壊してから原因を探す

症状を見たら、最初に「どのノードが動いているか」、次に「どの名前と型でつながっているか」、最後に「どんな値が来るか」を調べます。いきなりコードを書き直すと、どの変更が効いたか分からなくなります。

## 1回目　名前を間違える

完成例の送信ノード `range_talker` を動かし、受信ノードだけトピック名を変えます。

```bash
ros2 run patrol_lab range_listener --ros-args -r /practice/range:=/practice/wrong
```

```bash
ros2 node list --no-daemon --spin-time 3
ros2 node info /practice/range_listener --no-daemon --spin-time 3
ros2 topic list
ros2 topic info /practice/range --verbose --no-daemon --spin-time 3
```

症状と違いを記録し、受信を元の名前で起動して直ったことを確認します。

## 2回目　名前が合うのに届かない

距離センサーの実習では、最新の測定を頻繁に送るために `best_effort` を使います。送信側が `best_effort` のとき、受信側が `reliable` を要求すると、送信側がその要求を満たせません。

```bash
ros2 topic echo /practice/range sensor_msgs/msg/Range --qos-reliability reliable --timeout 3
```

3秒待っても距離が出ず、通信設定の警告が表示されます。次のコマンドで1件受け取れることを確認します。

```bash
ros2 topic echo /practice/range sensor_msgs/msg/Range --qos-reliability best_effort --once
```

[故障調査のひな形](../exercises/05-diagnosis.md)に、実行したコマンドと根拠になった出力を書きます。

## 3回目　データを記録し、もう一度見る

端末Aで `cd ~/ros2-study`、`pixi run demo-obstacle`。端末Bで学習環境を読み込み、記録を開始します。止まる瞬間も記録するには、端末Bで先に記録を開始してからデモを動かします。

```bash
mkdir -p recordings
ros2 bag record --storage mcap --output recordings/my_obstacle --topics /patrol/range /patrol/cmd_vel /patrol/odom
```

記録後に両方の端末で `Ctrl+C` を押します。もう一度記録するなら出力名を `my_obstacle_2` に変えます。実習用の走行記録も確認できます。

```bash
ros2 bag info data/obstacle_run
ros2 bag info recordings/my_obstacle
ros2 bag play recordings/my_obstacle --topics /patrol/range
```

別の端末で `ros2 topic echo /patrol/range` を先に起動して、再生で値が届くことを確かめます。速度や位置も再生するときは、実習用のシミュレータとコントローラーを終了した端末環境で行います。

**合格条件**は、名前の不一致とQoSの不一致を別々に再現し、どちらも根拠を示して直せることです。 [ヒントと解答](../solutions/05.md) · [公式の記録・再生チュートリアル](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Beginner-CLI-Tools/Recording-And-Playing-Back-Data/Recording-And-Playing-Back-Data.rst)
