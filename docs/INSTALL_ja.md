# QGIS but it’s 1995 の使い方

1. [インストール用ZIP（0.1.2）](https://github.com/tsujl/qgis-but-its-1995/raw/refs/heads/main/downloads/qgis_but_its_1995-0.1.2.zip) をダウンロードする．
2. QGISで「プラグイン」→「プラグインの管理とインストール」→「ZIPからインストール」を開く．
3. ダウンロードしたZIPを選び，インストールする．
4. 「QGIS but it’s 1995」を有効にすると，初回は自動で1995モードになる．

ツールバーの小さな「95」のモニターアイコンで，通常表示と1995モードを切り替えられる．
「プラグイン」→「QGIS but it’s 1995」→「Control Panel…」でも切り替えられる．
チェックボックスでは，よく使うツールのピクセルアイコンへの差し替えを設定できる．
選んだモードは次回起動時にも引き継がれる．プラグインを無効にすると，現在のセッションの外観が戻る．

GitHubから取得したソースには，インストール用ZIPを作るスクリプトを含めている．

```sh
python3 scripts/build_plugin.py
```

GitHubの「Download ZIP」で取得するものはソース一式なので，上のコマンドで作成したZIPをQGISに渡す．
リポジトリはPublicで，インストール用ZIPをリポジトリ内で配布している．GitHubリリースは作成していない．

macOSのタイトルバーや画面上部のシステムメニューはOS標準の表示のまま．
地図のデータや配色は変更しない．READMEのAucklandの背景地図は，撮影時に別途選択したBKG TopPlusOpenのグレースケール地図．出典は [SCREENSHOT_CREDITS.md](SCREENSHOT_CREDITS.md) に記載した．「95」の島と等高線は，表示確認用の架空データ．
確認範囲は [VALIDATION.md](VALIDATION.md) に記載した．
