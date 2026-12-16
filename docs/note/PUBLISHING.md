# note用の素材

本文は [ARTICLE.md](ARTICLE.md)．noteのエディタへ本文を貼り付け，画像を対応する位置へアップロードする．見出し画像は別途設定する．Markdown内のローカル画像参照は，noteへ自動アップロードされない．

記事は実装を説明する技術資料として構成した．QSSの適用と除去，QActionのアイコン管理，Qt 5／6対応，設定保存とunload，検証方法を扱う．Python・QSS・シェルの例はコードブロックとして配置する．Pythonは実装からの抜粋であり，記事のブロックを個別に実行してプラグイン全体を再現する構成ではない．

| 用途 | ファイル | サイズ |
| --- | --- | --- |
| note記事の見出し画像 | [note-cover.png](../note-cover.png) | 1280 × 670 px |
| 本文・GitHub READMEのメイン画像 | [qgis-1995.png](../qgis-1995.png) | 1440 × 940 px |
| 本文の設定画面 | [control-panel.png](../control-panel.png) | 実際のダイアログのサイズ |
| 比較用の通常表示 | [qgis-present.png](../qgis-present.png) | 1440 × 940 px |

見出し画像のサイズは [note公式の推奨](https://www.help-note.com/hc/ja/articles/360000231642-%E7%99%BB%E9%8C%B2%E7%94%BB%E5%83%8F%E3%81%AE%E6%8E%A8%E5%A5%A8%E3%82%B5%E3%82%A4%E3%82%BA%E4%B8%80%E8%A6%A7) に合わせた．いずれも10 MB未満のPNG．

画像の説明例：

> QGISをWindows 95風にするプラグイン「QGIS but it’s 1995」．地図は95の形をした架空の「1995 Island」．

推奨ハッシュタグ：`#QGIS` `#GIS` `#Python` `#個人開発` `#Windows95`

画像はQtのオフスクリーン描画で取得した実際のQGIS画面で，GUIを画像上で描き直したモックアップではない．地図と等高線風の線はオリジナルの架空データ．実測値やDEMから求めた地形図ではない．数字の形は手で定義したパスから生成し，外部の地図素材やフォントの輪郭を転用していない．

地図データは [1995-island.gpkg](../demo/1995-island.gpkg)，対応するQGISプロジェクトは [1995-island.qgz](../demo/1995-island.qgz)．同じフォルダに置いてプロジェクトを開く．

記事は，現在のPrivate設定・未配布の状態に合わせている．公開配布を始める場合には，末尾の案内を実際の配布先に合わせて更新する．noteへの投稿・公開操作は今回行っていない．
