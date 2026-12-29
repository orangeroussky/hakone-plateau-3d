# 箱根湯本 3D さんぽ

箱根湯本駅から旅館「月の宿 紗ら」までの一帯を、時刻を自由に動かしながら歩ける・飛べる Web 3D アプリです（スマートフォンの Chrome 向け）。

- 0:00〜24:00 の連続スライダー。太陽高度・方位は箱根の緯度経度と10月1日ごろの値で計算
- Three.js `Sky` + PMREM 環境マップ、ACES、2048px シャドウ、空の色に追従する大気遠近
- 夕方〜夜は窓・街灯・行灯が順に点灯
- 散歩モード（目線1.6m・地面と橋に接地・壁の当たり判定）と飛行モード


## 建物の外観について
- 建物の形と高さは PLATEAU、外観は実物の写真(各施設の公開写真、Wikimedia Commons)を目視で参考にして手続き的に描いた**近似**です。写真そのものは使っていません。
- 写真を見て個別に作った建物: 月の宿 紗ら、箱根湯本駅と歩道橋、箱根路 開雲、吉池旅館、湯本富士屋ホテル、はつ花本店、萬寿福旅館、横浜銀行、さがみ信用金庫、駅前商店街の一部。割り当ては `scripts/facades.py`、立体部材は `scripts/details.py` にあります。
- それ以外の建物は、規模と場所から推定した一般的な外観です。看板の文字は OpenStreetMap の店名で、書体・色・位置は実物と異なります。
- 歩道・白線・ガードパイプ・電柱と電線・街灯・車・自販機・のぼり・店内の商品は、写真で見た通りの様子に合わせて置いた**演出**です。1つ1つの位置や数は実物の記録ではありません。
- 店名が OpenStreetMap にない店には「おみやげ」「お食事処」など一般的な言葉の看板を付けています。
- PLATEAU の形状のうち、駅ホームの屋根から地面へ落ちていた不正な面を除き、アーチ壁に置き換えました。滝通りの車道の真上に単独で建っていた1棟(約60㎡)は、データの誤りとみて除いています。

## 動かし方

```
npm install
npm run dev      # http://localhost:5173
npm run build
```

## データと出典

| 内容 | 出典 |
|---|---|
| 建物(LOD2/LOD1)・地形・道路 | 国土交通省 [Project PLATEAU](https://www.mlit.go.jp/plateau/) 3D都市モデル 箱根町（2020年度）を加工。メッシュ 52396077 / 78 / 87 / 88 |
| 地面・屋根の色 | [国土地理院](https://maps.gsi.go.jp/development/ichiran.html) 全国最新写真（シームレス）を加工 |
| 川・橋・線路・経路・駅と宿の位置 | © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors（ODbL） |

**実データではないもの:** 箱根町の PLATEAU データには建物テクスチャが含まれないため、外壁の色と窓はシェーダーによる推定です。樹木（写真の緑から配置）、街灯、行灯、水面、橋の厚み・高欄も演出で、現地の外観とは異なります。

## モデルの再生成

`data/`（リポジトリには含めていません）に CityGML・OSM・写真を置き、順に実行します。

```
python scripts/prep_dem.py          # 地形TINの抽出
python scripts/fetch_photo.py       # 航空写真
python scripts/build_geometry.py    # 材質別ジオメトリ・経路・樹木
blender -b --python scripts/blender_build.py   # GLB (Draco) 出力
node scripts/e2e.mjs http://localhost:5173/    # 操作テスト
```
