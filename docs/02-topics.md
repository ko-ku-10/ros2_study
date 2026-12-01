# 第2週　送るノードと受け取るノードを書く

ノードはROS 2で動くプログラムの単位です。送る側をパブリッシャー、受け取る側をサブスクライバーと呼びます。両者が同じトピック名と型を使うと、別々に起動したプログラムが通信できます。

## 1回目　動く例を比べる

2つの端末で `cd ~/ros2-study`、`pixi shell`、`source install/local_setup.bash` の順に実行します。端末Aで送信、端末Bで受信を起動します。

```bash
ros2 run patrol_lab range_talker
```

```bash
ros2 run patrol_lab range_listener
```

送信側に `Sent 0.75 m`、受信側に `Received 0.75 m` が出ます。受信側だけ止めても送信側のタイマーが動き続けることを見ます。

## 2回目　自分のパッケージを作る

完成例を停止し、新しい端末で学習用の基盤を有効にします。

```bash
cd ~/ros2-study
pixi shell
mkdir -p ~/ros2-practice/src
cd ~/ros2-practice/src
ros2 pkg create --build-type ament_python --license Apache-2.0 range_practice --dependencies rclpy sensor_msgs
cp ~/ros2-study/exercises/02/*.py range_practice/range_practice/
```

`range_practice/setup.py` の `console_scripts` に次の2行を追加します。2つのPythonファイルを開き、`TODO` を埋めます。

```python
'range_talker = range_practice.range_talker:main',
'range_listener = range_practice.range_listener:main',
```

```bash
cd ~/ros2-practice
colcon build --symlink-install
source install/local_setup.bash
ros2 run range_practice range_talker
```

受信側は別の端末から `cd ~/ros2-study`、`pixi shell`、`source ~/ros2-practice/install/local_setup.bash` の順で入り、`ros2 run range_practice range_listener` を実行します。

## 3回目　自分の変更を確かめる

送信する距離を `0.75` から `1.20` にし、周期を1秒から0.5秒にします。受信側に新しい距離が出ること、`ros2 topic hz /practice/range` が約2 Hzになることを確かめます。`ros2 interface show sensor_msgs/msg/Range` で、単位とフィールドも確認します。

**合格条件**は、自分で作ったパッケージをビルドし、2つの端末で通信させられることです。 [ヒントと解答](../solutions/02.md) · [公式のPython送受信チュートリアル](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.rst)
