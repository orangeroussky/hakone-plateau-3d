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
- PLATEAU の形状のうち、駅ホームの棟は屋根や壁に不正な面があったため、線路より東の部分を外し、立体の部品に置き換えました(下記)。滝通りの車道の真上に単独で建っていた1棟(約60㎡)は、データの誤りとみて除いています。

## 車・橋・川・小物の造形について
- 車、橋、自販機、室外機、マンホールなどの部品は、Blender の造形機能を Python から呼び出して作っています(`scripts/parts_*.py`)。近くでは細かい形、遠くでは簡略形に切り替わります。
- あじさい橋(赤い高欄と擬宝珠)、旭橋(1933年、38.5mの鉄筋コンクリートのアーチ)、千歳橋(1930年、25.5m)は公開資料と写真を参考にしました。参考: [旭橋](https://tabi-mag.jp/kn0447) / [千歳橋](https://tabi-mag.jp/kn0448/) / [文化遺産オンライン](https://online.bunka.go.jp/heritages/detail/213617) / [土木学会](https://committees.jsce.or.jp/heritage/node/367)。寸法の細部は目視による近似です。
- 箱根湯本駅のホーム(波形屋根・アーチ・線路・列車)は、PLATEAU の屋根の折れ目の座標と、OpenStreetMap の線路・ホームの形に沿って `scripts/station.py` と `scripts/parts_station.py` で作っています。外観は Wikimedia Commons の写真(File:Hakone-Yumoto Station square 20110831.jpg、File:Hakone-Yumoto platforms 20160805.jpg ほか)を目視で参考にしました。停車中の列車は小田急60000形を参考にした近似でロゴはなく、もう1本の赤い電車、売店・ベンチ・照明の位置、寸法の細部は推定です。
- 湯本橋の高欄、滝通りの歩道・柵・街灯・川沿いの木立、箱根路 開雲と月の宿 紗らの外観、国道の路面標示とひさしは、[Mapillary](https://www.mapillary.com/) の街角写真を目視で参考にしました。投稿者: alt9800(2026年4月29日)、yumechan(2026年2月23日)、Neo0717(2024年2月4日)。写真は [CC BY-SA](https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data) で公開されているもので、写真そのものはこのアプリに含めていません。寸法と細かい位置は目分量です。
- 川沿いの周回コース(駅前 → あじさい橋 → 川岸の小道を川下へ → 石段 → 三枚橋 → 国道1号の川側の歩道 → 駅)は、道・橋・川の位置を OpenStreetMap と国土地理院の空中写真、高さを PLATEAU の地形から取り、`scripts/loop.py` で作っています。三枚橋の高欄と石張りの歩道、国道沿いの柵・街灯・石垣は Mapillary の写真を目視で参考にしました。
  - 推定したもの: 川岸へ下りる坂と石段の正確な位置・段数・幅、小道の舗装、石垣の積み方、川石の1つ1つ、生け垣、駐車場の枠線と車。川岸の道は、実際には増水や工事で通れないことがあります。
- 乗用車(軽・ミニバン・小型車・SUV・タクシー)は `scripts/parts_cars2.py` で、Blender の細分割曲面から作っています。特定の車種やメーカーの意匠・ロゴは使っていません。
- 早雲寺一帯(本堂・惣門・瓦門・鐘楼・北条五代の墓・門前の石畳)は、PLATEAUの建物枠・OSMの道・航空写真で位置を合わせ、次の公開写真を目視で参考にして造形しました。写真そのものは含めていません。
  - Wikimedia Commons: [本堂](https://commons.wikimedia.org/wiki/File:Hond%C5%8D_of_S%C5%8Dun-ji.jpg)・[北条五代の墓](https://commons.wikimedia.org/wiki/File:Late_H%C5%8Dj%C5%8D_Clan%27s_Graves.jpg)(立花左近、CC BY-SA 3.0)、[道沿いの門](https://commons.wikimedia.org/wiki/File:Sounzenji,Temple,Odawara_-_panoramio.jpg)(ikm、CC BY-SA 3.0)
  - Flickr(CCライセンス): cyberwonk さんの [本堂](https://www.flickr.com/photos/cyberwonk/25450041351/)・[梵鐘](https://www.flickr.com/photos/cyberwonk/15079307583/)・[惣門](https://www.flickr.com/photos/cyberwonk/53016542698/)
  - Mapillary: mura さん(2018年1月14日、CC BY-SA)の門前と参道
  - 推定したもの: 北条五代の墓の正確な位置、墓地の墓石、境内の庭石と植木、小堂と石碑の位置、石灯籠・手水鉢・掲示板・五輪塔(供養塔)・本堂裏の枯山水の位置と形、障子の桟や釘隠しなどの細部
- 道順と早雲寺の周りの建物には、軒の出・雨樋・棟・屋上の立ち上がり・土台・柱形・胴差しを `scripts/trim.py` で立体として足しています。寸法は一般的な値による推定です。壁の汚れ・ひび・外装材の種類・店内の商品も演出です。
- 線路敷と、駅に近い道路の一部は、地形データの格子(3m)では擁壁際が尖って見えるため、縦断と横断をならしています。
- 建物の輪郭は PLATEAU と OpenStreetMap を重ねて照合し(経路と早雲寺の近くでは重なりの中央値99.9%)、階数は OpenStreetMap の `building:levels` を優先しています。
- 川の堰と石組みの位置、駐車場の車の列、早雲寺の樹冠の範囲は、国土地理院の空中写真(全国最新写真)から読み取った座標です。堰の高さと車の車種・色は推定です。
- 駅前と商店街は Flickr の [Yuan](https://www.flickr.com/photos/js755332/43792175992/) さん・[jun560](https://www.flickr.com/photos/47741487@N06/52742335649/) さんの写真(CCライセンス)とも見比べました。
- 資料で確かめられなかった歩行者用の橋の高欄、川の段差や石の位置、窓枠・雨樋・側溝の細部は**想像による描き込み**です。のぼりと立て看板の文字は一般的な言葉です。

## 駅の中・線路・玉簾の滝・匠海について

- **箱根湯本駅の中**(改札階・西口の階段・ホームへの階段): 出入口・階段・店の位置は OpenStreetMap、改札口と天井・掲示のようすは Wikimedia Commons の写真を目視で参考にしました。推定したもの: 店・カフェ・旅行センターの内装、細かな寸法と配置、ホームへつながる床。
- **国道1号の線路沿い**: 石垣・白い柵・架線柱・踏切2か所。線路と踏切の位置は OpenStreetMap。推定したもの: 踏切の機器、石垣と石段の寸法、植え込み。
- **玉簾の滝・飛烟の滝(天成園の庭)**: 滝・池・小道の位置は OpenStreetMap、姿は公開写真を参考にしました。推定したもの: 岩の凹凸、池の縁石、敷石の並び、苔・小石・落ち葉、植栽、足湯の東屋、玉簾神社の社殿と石段、夜の照明、鯉と鴨の数。裏山の木は見た目を補うために足したものです。
- **箱根海鮮丼 匠海**: 位置と外観(黒い2階建て、木の看板、2階の窓)は Mapillary の休業時の写真を目視で参考にしました。**店内と営業中のようすは資料がなく、すべて想像です。** 両隣の建物の細部も推定です。
- **駅の券売機・窓口まわり**: 赤い帯の光る看板、クリーム色の壁と割り肌タイルの腰壁、白いカウンター、赤いベルトの仕切り、大画面の列は公開写真を目視で参考にしました。推定したもの: 券売機の台数・並び・画面・投入口の形、張り紙の内容。運賃は確認できないため、路線図には駅名だけを載せています。
- **籠淸 みつき店**(湯本702): 位置は OpenStreetMap、外観は Mapillary、1階の揚げかまぼこ売り場と2階「かまぼこ横丁」のようすは記事の写真を目視で参考にしました。推定したもの: 間取りと什器の配置、みやげ物売り場、2階とデッキのつなぎ方。看板はふつうの書体で、ロゴは入れていません。品名と値段は取材記事の時点のものです。
- 籠淸の参考ページ: [箱根ナビ](https://www.hakonenavi.jp/spot/1282) / [ウォーカープラス](https://www.walkerplus.com/article/1440567/) / [FMヨコハマ](https://www.fmyokohama.jp/parkcity/2024/06/post-139.html) / [たびうらら](https://www.tabiulala.com/odahako/spot304/) / [aumo](https://aumo.jp/articles/21216)
- 参考にしたページ: [マップル 玉簾の滝](https://www.mapple.net/spot/14017148/) / [箱根ジオパーク](https://www.hakone-geopark.jp/area-guide/hakone3/012tamadarenotaki.html) / [ニッポン旅マガジン](https://tabi-mag.jp/kn0140) / [天成園](https://www.tenseien.co.jp/en/facilities.html) / [Commons 玉簾の滝](https://commons.wikimedia.org/wiki/File:191102_Tamadare-no-taki_Hakone_Japan01s.jpg) / [Commons 飛烟の滝](https://commons.wikimedia.org/wiki/File:191102_Hien-no-taki_Hakone_Japan01s5.jpg) / [Commons 改札口](https://commons.wikimedia.org/wiki/File:Hakone-Yumoto_Gate.JPG) / [箱根ナビ](https://www.hakonenavi.jp/transportation/station/hakone-yumoto) / [Mapillary](https://www.mapillary.com/app/?pKey=294056685582150)。写真そのものは使っていません。

## 駅前の階段・青いロマンスカー・池・雨について

- **駅前の階段と2階デッキ(湯悠デッキ)**: 位置と線形は OpenStreetMap、階段・屋根・木目の塔のようすは Mapillary の街角写真(2026年)を目視で参考にしました。PLATEAU で建物として入っていた階段とエレベーター塔の棟は外し、歩いて上れる立体に置き換えています(`scripts/yudeck.py`)。段数・手すり・エレベーター内部は推定で、エレベーターは動きません。
- **ロマンスカー**: 利用者提供の写真から小田急60000形(MSE)と判断し、6両で造形しました。ロゴは入れていません。
- **天成園の池側の室内**: 間取りや家具の公開資料が見つからず、**1階ロビーと2階の食事処は想像です**。鯉・マガモ・アヒルの数と種類も演出です。
- **商店街と川岸**: 駅前の数棟の外壁・日よけ、川石と芝の色は、利用者提供の写真(3月末)を目視で参考にしました。写真そのものは含めていません。
- **雨**: 「雨を降らせる」ボタン、または URL の `?rain=1` で降ります。真上から見た高さの地図を作り、屋根の下では降らず、濡れもしないようにしています(`src/rain.js`)。

## 操作と画質

- スマホ: 左スティックで移動、右スティックで視点(画面のスワイプでも視点を動かせます)
- 「行き先を選ぶ」で8か所へ移動、「歩く/飛ぶ」でモード切り替え、「景色だけ」で操作部品を隠せます。画質を切り替えても、場所・時刻・雨はそのまま残ります。
- 樹木は `src/trees.js` で幹・枝・葉を持つ3種(常緑広葉樹・ケヤキ型・杉)を作り、距離で描き分けています。1本ごとの樹種は推定です。
- PC: 画面をクリックするとマウスで見回し、WASDで移動、Shiftで走る、Escで終了
- 画質はスマホなら「軽量」、PCなら「高画質」を自動で選びます。画面右上のボタン、またはURL末尾の `?q=lo` / `?q=hi` で切り替えられます。
- 高画質版は、接地部の陰、光のにじみ、細かい影、壁や石畳の凹凸、葉の量、草・落ち葉、車の細部などを追加します。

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
# 上の2つは sh scripts/rebuild.sh でまとめて実行できます(橋の高さが変わると橋の部品も作り直します)
sh scripts/parts.sh                 # 車・橋・小物の部品 (Blender)
node scripts/e2e.mjs http://localhost:5173/    # 操作テスト
```
