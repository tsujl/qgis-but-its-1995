# Windows 95風のGUIテーマをQGISプラグインで実装する

QGISのボタン，入力欄，ドックパネルなどをWindows 95風に変更するプラグイン「QGIS but it’s 1995」を実装した．この記事では，QtのスタイルシートをQGIS全体へ適用する方法と，有効化前の状態へ戻す処理を説明する．

![QGISにWindows 95風テーマを適用した画面](../qgis-1995.png)

画面はQGIS 4.4でプラグインを読み込み，Qtのオフスクリーン描画で取得したもの．地図に表示している「95」の島は，撮影用に生成した架空データである．

## 1．変更する対象とファイル構成

外観の変更には，Qt Widgetsのスタイルシート（QSS）と，既存のQActionが持つアイコンの差し替えを使った．QSSはウィジェットの種類や状態をセレクタで指定し，背景色，枠線，余白などを設定する仕組みである．[Qt公式資料](https://doc.qt.io/qt-6/stylesheet.html)

QGISのソースをビルドし直す必要はなく，通常のPythonプラグインとして読み込める．主なファイルは次のとおり．

```text
qgis_but_its_1995/
├── __init__.py          # classFactory(iface)
├── metadata.txt         # 名前，対応バージョンなど
├── plugin.py            # QAction，設定画面，設定保存
├── theme.py             # QSSの適用・除去，アイコンの復元
└── assets/
    ├── classic.qss      # 各ウィジェットの外観
    └── icons/*.svg      # 自作のピクセルアイコン
```

`plugin.py`がQGISへの登録を担当し，`theme.py`が外観に関する状態を管理する．地図レイヤやレンダラーを書き換える処理はプラグインに含めていない．

## 2．QGISへの登録とモード切り替え

QGISは`__init__.py`の`classFactory(iface)`から`RetroPlugin`を生成し，`initGui()`でGUIを登録する．プラグインを解除するときの後始末は`unload()`に実装した．

QGISから渡される`iface`を使い，ツールバーとプラグインメニューへQActionを登録する．`initGui()`の該当部分は次のとおり．以下のコードは，特記したものを除き実装からの抜粋である．

```python
self.action = QAction(icon, "1995 mode", self.iface.mainWindow())
self.action.setCheckable(True)
self.action.toggled.connect(self.set_enabled)

self.iface.addToolBarIcon(self.action)
self.iface.addPluginToMenu(NAME, self.action)
self.action.setChecked(
    self.settings.value(PREFIX + "enabled", True, type=bool)
)
```

`set_enabled()`からテーマの適用・解除を呼ぶ．初回は保存値がないため有効になり，次回以降は前回の選択を復元する．

```python
def set_enabled(self, enabled):
    if enabled:
        self.theme.enable(
            self.settings.value(PREFIX + "pixel_icons", True, type=bool)
        )
    else:
        self.theme.disable()
    self.settings.setValue(PREFIX + "enabled", bool(enabled))
    self._sync_panel()
```

設定は`QSettings`の`qgis_but_its_1995/`配下へ保存する．保存する値は`enabled`と`pixel_icons`の2つで，QGIS自身のテーマ設定には書き込まない．

## 3．QSSをアプリケーション全体へ適用する

適用先は，`iface.mainWindow()`ではなく`QApplication.instance()`とした．メインウィンドウに加えて，後から開くQt Widgetsのダイアログにも共通の指定を反映するためである．

既存のQSSにはQGISや他のプラグインの指定が含まれる可能性がある．そこで，自分のQSSを開始・終了マーカーで囲み，既存の文字列の末尾へ追加する．

```python
BEGIN = "/* QGIS_BUT_ITS_1995_BEGIN */"
END = "/* QGIS_BUT_ITS_1995_END */"
BLOCK = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)


def without_retro(text):
    return BLOCK.sub("", text)
```

有効化時には，自分のブロックを一度除去してから追加する．設定変更などで`enable()`を繰り返し呼んでも，同じQSSが重複しない．

```python
app = QApplication.instance()
base = without_retro(app.styleSheet())
app.setStyleSheet(base + BEGIN + "\n" + stylesheet() + "\n" + END)
```

`stylesheet()`は`assets/classic.qss`を読み込み，`@FONT@`を使用可能なフォント名に，`@ASSETS@`を画像ディレクトリのパスに置き換える．

無効化時も，その時点のQSSから自分のブロックを除去する．

```python
current = app.styleSheet()
cleaned = without_retro(current)
if cleaned != current:
    app.setStyleSheet(cleaned)
```

有効化時のQSS全体を保存して後から上書きすると，その間に追加された別のスタイルも失う．現在の文字列から自分のブロックだけを取り除く構成にすることで，ブロック外の変更を残している．

ただし，別のテーマがQSS全体を置き換えた場合には，このプラグインの指定も消える．現実装にはテーマ変更を監視して再適用する機能はなく，オフ・オンで適用し直す．

## 4．立体的なボタンを枠線で表現する

Windows 95風のボタンは，背景を`#c0c0c0`とし，上・左の枠線を白，下・右を暗い灰色にすることで表現した．押下時には明暗を反転させる．次は`classic.qss`からボタンに関係する指定を抜き出した例である．

```css
QPushButton, QToolButton {
    background-color: #c0c0c0;
    color: #000000;
    border-top: 2px solid #ffffff;
    border-left: 2px solid #ffffff;
    border-right: 2px solid #404040;
    border-bottom: 2px solid #404040;
    border-radius: 0px;
}

QPushButton:pressed, QToolButton:pressed, QToolButton:checked {
    border-top-color: #404040;
    border-left-color: #404040;
    border-right-color: #ffffff;
    border-bottom-color: #ffffff;
    background-color: #b0b0b0;
}
```

入力欄には逆向きの枠線を指定し，背景を白にする．選択項目には濃紺の背景と白い文字を使う．ドックパネルの見出しは`QDockWidget::title`，タブは`QTabBar::tab`など，ウィジェットごとのサブコントロールへ指定した．

設定画面には`QDialog.setStyleSheet()`でも同じQSSを適用している．このため，QGIS全体の1995モードを解除しても，設定画面自体はクラシックな外観を保つ．

### メニュー付きツールボタンの領域を確保する

初版では，分割メニューの幅だけを指定し，親ボタンの右余白を増やしていなかった．このため，メニュー領域がアイコンの右側に重なった．0.1.1では，`MenuButtonPopup`に対応する`popupMode="1"`のボタンへ，メニューの幅を含む右余白を指定した．

```css
QToolButton { padding: 4px; margin: 1px; }
QToolButton[popupMode="1"] { padding-right: 18px; }
QToolButton::menu-button {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 13px;
    border-left: 1px solid #808080;
}
```

右側の18 pxは，通常の余白4 pxと，メニュー部分13 px＋境界線1 pxの合計である．分割しないメニューの矢印は，`::menu-indicator`で下端の余白へ配置した．また，ツールバーの幅が不足したときに表示されるQtの`qt_toolbar_ext_button`は固定幅なので，余白を0，枠線を1 pxとする個別指定を加えた．通常のボタンと同じ余白を適用すると，「»」自体が隠れるためである．

この修正は，単色の正方形アイコンを描画して全ピクセルが残るか検査した．Qt 5／6で，アイコンサイズ16・24・32・48 px，表示倍率100・150・200%を確認した．テストはmacOS上のオフスクリーン描画であり，Windows実機での確認とは区別している．

### チェックボックスは，描画するクラスごとに指定する

0.1.1までは通常の`QCheckBox::indicator`だけを指定していたため，Scale Bar設定の「Enable Scale Bar」で枠が消えていた．この項目はチェック可能な`QGroupBox`の見出しであり，別の`::indicator`を使う．0.1.2では，グループ見出しと表・ツリー内のチェックにも同じ指定を適用した．

```css
QCheckBox::indicator, QGroupBox::indicator, QAbstractItemView::indicator {
    width: 16px;
    height: 16px;
    border: none;
    background: transparent;
    image: url("@ASSETS@/icons/checkbox-unchecked.svg");
}
```

未チェック・チェック・中間状態と，それぞれの無効状態には個別のSVGを用意している．白背景の表でも枠の四辺が見えるよう，枠もSVG内に含めた．グループ見出しには縦の余白を設け，150%表示で枠の上端が欠けるケースも修正した．メニュー内の選択行では，濃紺の背景に対してチェック印を白くする．

検証では通常のチェック，グループ見出し，折り畳み可能な見出し，リスト・ツリー・表を使い，各68通りの状態をQt 5／6と100・150・200%表示で確認した．さらにQGIS 3.44と4.4本体のScale Bar設定を開き，未チェック時の枠とクリックによる切り替えを確認している．

![プラグインの設定画面](../control-panel.png)

## 5．既存ツールのアイコンを差し替え，必要な場合だけ戻す

保存やズームなどのアイコンは，`iface.actionSaveProject()`などの公開APIからQActionを取得して差し替える．表示言語によって変わるメニュー文字列を検索する実装にはしていない．[QgisInterfaceのAPI](https://www.qgis.org/pyqgis/master/gui/QgisInterface.html)

`theme.py`には，APIのメソッド名とSVGファイル名の対応表を持たせた．存在しないメソッドや，取得できなかったQActionはスキップする．差し替える直前のQIconと，適用後の`cacheKey()`を保存する．

```python
replacement = QIcon(str(ASSETS / "icons" / (filename + ".svg")))
original = QIcon(action.icon())
action.setIcon(replacement)
self._icons.append((action, original, action.icon().cacheKey()))
```

無効化時には，QActionがまだ存在し，現在のアイコンのキーが適用時と一致するときに戻す．

```python
for action, original, applied_key in self._icons:
    if not sip.isdeleted(action) and action.icon().cacheKey() == applied_key:
        action.setIcon(original)
self._icons.clear()
```

途中で別のプラグインが異なるQIconへ差し替えていた場合，そのアイコンを上書きしないための判定である．`cacheKey()`はQIconを識別するキーであり，画像のピクセルを比較しているわけではない．[QIconのAPI](https://doc.qt.io/qt-6/qicon.html#cacheKey)

SVGは16×16などの整数座標で図形を定義し，`shape-rendering="crispEdges"`を指定した自作素材である．生成元は`scripts/generate_icons.py`に置いている．差し替えるのは対応表に載せた一部の操作で，QGISの全アイコンを置き換えているわけではない．

## 6．Qt 5／6のAPI差と終了処理

QGIS 3系と4系の両方で読み込めるよう，Qtのクラスは`qgis.PyQt`からインポートした．QActionの配置が異なるため，次の分岐を置いている．

```python
try:
    from qgis.PyQt.QtGui import QAction      # Qt 6
except ImportError:
    from qgis.PyQt.QtWidgets import QAction  # Qt 5
```

フォント一覧の取得にも差がある．Qt 6では`QFontDatabase.families()`，Qt 5では`QFontDatabase().families()`を使い，前者が`TypeError`になった場合に後者へ切り替える．Tahomaなどの候補を順に探し，見つからなければ現在のアプリケーションフォントを使う．フォントファイルは同梱していない．

プラグインの`unload()`では，テーマを解除し，設定ダイアログを閉じ，登録したQActionをツールバーとメニューから取り除いて`deleteLater()`を呼ぶ．ここでは次回起動用の`enabled`の値を書き換えない．現在のセッションの後始末と，次回起動時の設定を分けて扱っている．

## 7．変更できる範囲と制約

QSSはQt Widgetsを対象にする．macOSのネイティブメニューバー，OSのウィンドウ枠，ネイティブのファイル選択ダイアログは同じ方法で統一できない．Qt Quick／QMLやWebViewの内容，独自に描画するウィジェットも対象外である．各ウィジェットに個別のQSSが指定されている場合には，アプリケーション側の指定が優先されないこともある．

また，フォントや余白の変更でGUIの配置が変わると，地図キャンバスのサイズも変わり得る．QGISがプロジェクトを変更済みと扱う可能性があるため，プラグイン側で変更フラグを強制的に消す処理は入れていない．

## 8．検証した内容

ローカルの確認環境はmacOSで，QGIS 3.44.15／Qt 5とQGIS 4.4.0／Qt 6を使った．各環境で7件のQt／QGIS統合テストを実行している．

テストでは，QSSとアイコンの復元，QSSの重複防止，途中で加えられた別のスタイルやアイコン変更の保持，設定保存，ダイアログ操作，`unload()`時の登録解除を確認した．テスト用の`iface`は，実際のQtウィジェットと`QgsMapCanvas`を使ったアダプターであり，これだけではQGIS本体のプラグイン読み込みの確認にはならない．

別途，QGIS 4.4本体を一時プロファイルで起動し，実際のプラグインローダー経由で，有効化・切り替え・無効化を確認した．その前後で，レイヤID，形状，CRS，レンダラー定義，キャンバスの背景色が変わらないことを確認している．

```sh
# macOSのQGIS同梱Pythonを使う統合テスト
python3 scripts/qgis_python.py tests/qgis_runtime.py
QGIS_APP=/Applications/QGIS.app python3 scripts/qgis_python.py tests/qgis_runtime.py

# QGIS本体での読み込み確認とスクリーンショット取得
python3 scripts/run_desktop_check.py
```

一時プロファイルのQGIS 4起動時には，macOS Keychainへの初期化処理で待機が発生した．テスト用プロファイルだけでパスワードヘルパーを無効にして回避している．この設定は起動スクリプト側にあり，プラグインの処理には含まれない．

GitHub ActionsではPythonの構文とインストールZIPを検査している．Qt／QGIS統合テストやデスクトップ確認はCIには含めていない．Windows，Linux，ネイティブmacOS描画での外観，すべてのダイアログや他プラグインとの組み合わせは未検証である．`metadata.txt`の最小バージョンは3.40だが，3.40そのものでは確認していない．

## 9．撮影用地図の生成とプラグインのパッケージ化

「95」の地図は，プラグインとは別の`scripts/demo_island.py`で生成する．9は楕円とベジェ曲線の中心線をバッファ化して結合し，5は折れ線とベジェ曲線をバッファ化した．中心線からのバッファ距離は365で，EPSG:3857の座標上で形を作っている．実在の場所への対応は持たせていない．

海岸線には頂点の法線方向への小さな変位を加えた．内部の線は，海岸線の内側に48，96，144，192，240，288，330の負のバッファを作り，簡略化と平滑化を施した境界線である．標高データから計算した等高線ではなく，線の属性`level`も標高値ではない．

生成したレイヤはGeoPackageへ保存し，同じフォルダのQGISプロジェクトから相対パスで参照する．スクリーンショットは，この地図を読み込んだQGISの`window.grab()`から出力した．

プラグインのインストールZIPは，次のコマンドで作成する．

```sh
python3 scripts/build_plugin.py
```

出力は`dist/qgis_but_its_1995.zip`．ZIP直下に`qgis_but_its_1995/`を置き，その中に`metadata.txt`と`__init__.py`などを収める．記事や撮影用の地図データは含めない．QGISの「ZIPからインストール」で読み込める構成である．ソースは [GitHubで公開](https://github.com/tsujl/qgis-but-its-1995) しており，[インストール用ZIP（0.1.2）](https://github.com/tsujl/qgis-but-its-1995/raw/refs/heads/main/downloads/qgis_but_its_1995-0.1.2.zip) もリポジトリ内から取得できる．GitHubリリースは作成していない．

実装と検証作業にはCodexを使用した．
