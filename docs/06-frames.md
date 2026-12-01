# 第6週　車体とセンサーの座標をつなぐ

`odom` は、この実習で部屋を表す座標です。`base_link` は車体と一緒に動き、`range_link` はセンサーの位置に固定されています。車体が回ればセンサーも回ります。この関係を変換として送るのが `tf2` です。

## 1回目　位置と向きを見る

完成例のワークスペースを読み込んだ端末で、巡回を自動開始せずに起動します。

```bash
ros2 launch patrol_lab patrol.launch.py autostart_route:=false
```

別の端末で実行します。

```bash
ros2 topic echo /patrol/odom --once
ros2 run tf2_ros tf2_echo odom base_link
```

最初の位置は x と y が約0.5 mです。`tf2_echo` は表示を続けるので、値を見たあとに `Ctrl+C` で止めます。

## 2回目　2リンクのロボットを書く

[URDFのひな形](../exercises/06/patrol.urdf)を練習場所にコピーします。`base_link` と `range_link` を固定ジョイントでつなぎます。センサーの取付位置は、車体から前10 cm、上5 cmです。

完成例を止め、練習用のURDFを読み込みます。次の例ではコピー先を `~/ros2-practice/patrol.urdf` にしています。

```bash
ros2 run robot_state_publisher robot_state_publisher --ros-args \
  -p "robot_description:=$(cat ~/ros2-practice/patrol.urdf)"
```

別の端末で `ros2 run tf2_ros tf2_echo base_link range_link` を実行します。`Translation: [0.100, 0.000, 0.050]` が出れば、固定位置を表せました。

## 3回目　車体を約90度回す

手作りの `robot_state_publisher` を終了し、完成例を自動巡回オフで起動します。別の端末から、真上にある目的地を送ります。このコマンドの作り方は次の章で扱います。

```bash
ros2 action send_goal /patrol/go_to_waypoint patrol_interfaces/action/GoToWaypoint '{x: 0.5, y: 2.5}'
```

到着後に `tf2_echo odom base_link` と `tf2_echo odom range_link` を別々に実行し、位置を比べます。回る前はセンサーが車体より x 方向に約10 cm先で、回ったあとは y 方向に約10 cm先です。丸めや停止の許容差で数mmずれることがあります。

**合格条件**は、2リンクのモデルを自分で作り、車体を回したあとにセンサーの位置がどう変わるかを説明できることです。 [ヒントと解答](../solutions/06.md) · [公式のtf2実習](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Intermediate/Tf2/Tf2-Main.rst)
