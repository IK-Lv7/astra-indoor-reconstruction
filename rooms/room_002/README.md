# Room 002 — ツインベッドのホテル客室

入力写真3枚を参考に、編集可能なBlenderシーンと画像・検出ラベルを生成。
寸法、未撮影部分、布や壁紙の細部は推定・近似です。

- [成果物一覧](runs/run_001/index.html)
- [静止画](runs/run_001/renders/view_01.png)
- [Blenderモデル](runs/run_001/models/scene.blend) / [GLB](runs/run_001/models/scene.glb)
- [移動カメラGIF](runs/run_001/walkthrough/walkthrough.gif) / [検出枠付き](runs/run_001/walkthrough/walkthrough_labeled.gif)
- [360° GIF](runs/run_001/orbit/orbit.gif) / [検出枠付き](runs/run_001/orbit/orbit_labeled.gif)
- [検出ラベル](runs/run_001/labels/labels.json)
- [生成記録](runs/run_001/manifest.json) / [評価と限界](runs/run_001/evaluation/notes.md)

Blender 4.5.3 / Cycles / OpenImageDenoise。静止画5枚、各GIF36フレーム。
権利情報・推定寸法は [room.yaml](room.yaml) に記録。
