# 第7週　途中で取り消せる移動指示を作る

トピックは距離のような連続データ、サービスはリセットのような短い操作に使いました。目的地への移動には時間がかかります。Actionは、指示を受け取ってから進捗を送り、最後に結果を返し、途中のキャンセルも受け付けられます。

## 1回目　自分のAction型をビルドする

新しいPixiシェルで練習用のワークスペースに入ります。

```bash
cd ~/ros2-practice/src
ros2 pkg create --build-type ament_cmake --license Apache-2.0 practice_interfaces
mkdir -p practice_interfaces/action
cp ~/ros2-study/exercises/07/GoToWaypoint.action practice_interfaces/action/
```

`---` に囲まれた三つの欄に、ゴール、結果、途中経過を書きます。ゴールに `float64 x` と `float64 y`、結果に `string reason`、進捗に `float64 remaining_distance_m` が必要です。 `CMakeLists.txt` の `ament_package()` より上に追加します。

```cmake
find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME} "action/GoToWaypoint.action")
ament_export_dependencies(rosidl_default_runtime)
```

`package.xml` の `<export>` より上に追加します。

```xml
<buildtool_depend>rosidl_default_generators</buildtool_depend>
<depend>action_msgs</depend>
<exec_depend>rosidl_default_runtime</exec_depend>
<member_of_group>rosidl_interface_packages</member_of_group>
```

```bash
cd ~/ros2-practice
colcon build --symlink-install --executor sequential
source install/local_setup.bash
ros2 interface show practice_interfaces/action/GoToWaypoint
```

## 2回目　サーバーを書く

[サーバーのひな形](../exercises/07/waypoint_server.py)を練習場所にコピーします。ひな形は仮の残り距離を使うので、ロボットの移動と切り離してActionだけを確認できます。まず `publish_feedback` と成功時の結果を完成させます。次に `is_cancel_requested` を見て、`canceled()` と `reason='canceled'` を返す分岐を足します。

```bash
python waypoint_server.py
```

別の端末から、練習用ワークスペースを読み込んで試します。

```bash
ros2 action send_goal /practice/go_to_waypoint practice_interfaces/action/GoToWaypoint '{x: 4.0, y: 1.0}' --feedback
```

## 3回目　クライアントを書き、実際の移動で確認する

[クライアントのひな形](../exercises/07/waypoint_client.py)を完成させます。ゴールの送信、受理されたかの確認、結果の受信を分けて書きます。 次に完成例を `autostart_route:=false` で起動し、別の端末から指示を送ります。

```bash
ros2 action send_goal /patrol/go_to_waypoint patrol_interfaces/action/GoToWaypoint '{x: 2.5, y: 0.5}' --feedback
```

離れた目的地へ向かっている途中で、指示を送った端末の `Ctrl+C` を押します。シミュレータ側に「キャンセル」と速度0が出るか確認します。サンプルの `controller.py` では、タイマーが距離・位置・速度を処理し、Actionはその終了を待ちます。

**合格条件**は、独自の型がビルドでき、CLIと自作クライアントの両方から指示を送り、成功とキャンセルを再現できることです。 [ヒントと解答](../solutions/07.md) · [公式のPython Action実習](https://raw.githubusercontent.com/ros2/ros2_documentation/jazzy/source/Tutorials/Intermediate/Writing-an-Action-Server-Client/Py.rst)
