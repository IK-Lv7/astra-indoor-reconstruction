# room_001 — 寝室

現在のフル成果物は **[run_001](runs/run_001/index.html)** です。
参照写真2枚をもとに作った部屋を、承認済みの照明・反射(元run_010)で全視点に展開したものです。

- **[画像・GIFのギャラリー](runs/run_001/index.html)**
- [Blenderシーン](runs/run_001/models/scene.blend) / [GLB](runs/run_001/models/scene.glb)
- [ベッド側](runs/run_001/renders/view_01.png) / [収納・鏡側](runs/run_001/renders/view_02.png)
- [室内360° GIF](runs/run_001/orbit/orbit.gif) / [検出枠付きGIF](runs/run_001/orbit/orbit_labeled.gif)
- [ウォークスルーGIF(部屋を歩きながら見回す)](runs/run_001/walkthrough/walkthrough.gif) / [検出枠付き](runs/run_001/walkthrough/walkthrough_labeled.gif)
- [静止画の検出ラベル](runs/run_001/labels/labels.json) / [周回各フレームのラベル](runs/run_001/orbit/labels.json)
- [実行記録](runs/run_001/manifest.json) / [原文プロンプト](runs/run_001/prompt.md)
- [検証と制約](runs/run_001/evaluation/notes.md)

静止画は5視点・1280×720、周回は36フレーム・640×480。どちらもCycles＋OpenImageDenoiseです。
検出対象は10クラス・15個体。

固定位置からの回転だけだと「360度カメラがあるだけ」に見えるという指摘を受け、通路(X=1.0、
Y=0.45〜3.15)を往復しながら視線を左右に振る「ウォークスルー」デモ(60フレーム、EEVEE)を
追加しました。任意の位置・向きから描画できることがより伝わりやすくなっています。

寸法や未撮影部分は推定で、ラベルは遮蔽を考慮しない投影矩形です。
GLBはプロシージャル材質とCyclesの見た目を完全には保持できません。確認には.blendを使ってください。
写真の情報と来歴は [room.yaml](room.yaml) に記録しています。

以前は`run_004`〜`run_011`まで多数の試行錯誤(照明・材質調整・単一視点比較など)がありましたが、
最終結果が承認された時点で不要になったため、2026-09-11にすべて削除して`run_001`として
番号を振り直しました。経緯は[room.yaml](room.yaml)の`provenance`を参照してください。

再生成時はAGENTS.mdに従い、新しいrun_NNNへスクリプトをコピーしてください。
