# 第4週　起動ファイル、設定、リセットサービス

ノードを一つずつ起動できるようになったら、セットで起動する記述を作ります。速度や距離のように試行のたびに変える値は設定に置きます。リセットは一度呼んで結果を受け取る操作なので、サービスにします。

## 1回目　2本のノードを同時に起動する

[launchのひな形](../exercises/04/practice.launch.py)を練習場所にコピーして、`range_practice` の送信側と受信側を登録します。練習用ワークスペースを読み込んだ端末から、ファイルへのパスで起動できます。

```bash
ros2 launch ~/ros2-practice/practice.launch.py
```

`Ctrl+C` を押し、両方のノードが終了することを観察します。

## 2回目　PythonからYAMLへ設定を移す

完成例を起動するとき、既存の設定ファイルをコピーして変更できます。

```bash
cd ~/ros2-study
cp src/patrol_lab/config/patrol.yaml ~/ros2-practice/my-patrol.yaml
nano ~/ros2-practice/my-patrol.yaml
pixi run demo-obstacle "params_file:=$HOME/ros2-practice/my-patrol.yaml"
```

`# stop_distance: 0.30` のコメントを外して `0.45` にします。小数点とインデントを保ちます。別の端末で `ros2 param get /patrol/controller stop_distance` を実行し、`Double value is: 0.45` が出るか確かめます。次に自分の停止ノードにも `declare_parameter` を追加し、同じ要領で設定します。

## 3回目　呼ぶと初期状態へ戻る操作を作る

```bash
cd ~/ros2-study
pixi run demo-obstacle
```

「障害物で停止」が出たあとに、別の端末で実行します。

```bash
ros2 service list
ros2 service type /patrol/reset
ros2 service call /patrol/reset std_srvs/srv/Trigger '{}'
ros2 topic echo /patrol/odom --once
```

`success=True` が返り、x と y が `0.5` になります。[リセットのひな形](../exercises/04/reset.py)を使い、停止中だけ位置を戻す関数をまず自作します。その関数を、`create_service(Trigger, 'reset', ...)` に登録したコールバックから呼びます。

**合格条件**は、2つのノードを1コマンドで起動し、設定ファイルを変更して走らせ、停止後にサービスで初期状態へ戻せることです。 [ヒントと解答](../solutions/04.md)
