# 第3週　距離で速度を決め、途絶で止める

距離を受け取った瞬間だけ速度を決めると、受信そのものが止まったときに停止を判断できません。受信したときに値と時刻を保存し、一定周期のタイマーで新しさを調べます。

## 1回目　判断だけを書く

[制御のひな形](../exercises/03/stop_policy.py)を練習場所にコピーします。同じ場所に[テスト](../exercises/03/stop_policy_checks.py)も置きます。次の表を、上から順にPythonで判定します。

| 状況 | 速度と理由 |
|---|---|
| まだ距離を受け取っていない、あるいは最後の受信から0.5秒以上 | `0.0, 'sensor_timeout'` |
| 距離が0.30 m以下 | `0.0, 'obstacle'` |
| 距離が0.30 mより大きい | `0.25, 'clear'` |

```bash
cd ~/ros2-study
pixi shell
cd ~/ros2-practice
cp ~/ros2-study/exercises/03/*.py .
python -m pytest -q stop_policy_checks.py
```

## 2回目　判断をノードにする

`range_practice` に `stop_guard` を追加します。先週の受信ノードを出発点にして、`/practice/range` を受け取ったときに `time.monotonic()` を保存します。0.1秒間隔のタイマーから制御関数を呼び、`geometry_msgs.msg.Twist` の `linear.x` を `/practice/cmd_vel` に送ります。パッケージの実行依存に `geometry_msgs` を、`console_scripts` に新しいノードを追加します。

送信ノードのタイマーを0.1秒間隔にしてから起動します。0.5秒の停止判定より短い間隔でデータを届けるためです。`ros2 topic echo /practice/cmd_vel` を開き、送信側だけを `Ctrl+C` で止めると `0.25` から `0.0` へ変わることを確認します。

## 3回目　完成例でいろいろな停止を観察する

完成例の端末で次を実行します。

```bash
cd ~/ros2-study
pixi run demo
```

巡回中に別の端末から、シミュレータの距離だけを止めます。

```bash
ros2 param set /patrol/simulator range_enabled false
```

`sensor_timeout` が出たあとに `range_enabled true` に戻しても、その回の巡回は再開しません。新しい走行を試すにはデモを起動し直します。

**合格条件**は、正常、障害物、データ途絶の3つのテストに合格し、受信と停止判定を別の処理にした理由を話せることです。 [ヒントと解答](../solutions/03.md)
