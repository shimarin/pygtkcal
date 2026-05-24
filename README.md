# Python GTK4 カレンダー

Python と GTK4 を使用した、視認性の高いシンプルなデスクトップカレンダーアプリです。遠くからでも日付が確認しやすいよう、大きなフォントと日本式の表示を採用しています。

## 主な機能

- **日本式の表示**: ヘッダーを「2026年4月」のように表示し、月を強調しています。
- **日曜・祝日の強調**: 日曜日と日本の祝日を赤色で表示します（祝日データは内閣府のCSVを自動取得）。
- **土曜の強調**: 土曜日を青色で表示します。
- **高い視認性**: 曜日と日付に大きなフォントを採用し、離れた場所からでも見やすくなっています。
- **前後月の表示**: 前月と翌月の日付も、半分のサイズと半透明のスタイルで表示します。
- **モダンなUI**: 
  - ウィンドウ枠（タイトルバー）のないクリーンな外観。
  - ウィンドウ内のどこをドラッグしても移動可能。
  - 右下のハンドルで自由にリサイズ可能。
  - 右クリックメニューからアプリを終了。
- **自動更新**: 起動したままにしておくと、日付が変わったタイミングで表示が自動更新されます。

## セットアップ

### 必要条件

- Python 3.x
- GTK 4
- PyGObject

### インストール（Gentoo Linux の場合）

```bash
# 必要に応じて依存パッケージをインストール
sudo emerge --ask dev-python/pygobject gui-libs/gtk
```

## 使い方

以下のコマンドでアプリを起動します：

```bash
python3 pygtkcal.py
```

- **移動**: ウィンドウ内を左クリックしてドラッグ。
- **リサイズ**: 右下のアイコンをドラッグ。
- **終了**: ウィンドウ内を右クリックして「終了」を選択。

## ビルド / インストール

zipapp によりシステム Python 前提の単一実行ファイル (`build/pygtkcal`) を作り、
GNU 流の `make install` でインストールします。

```bash
# ビルドのみ
make                              # -> build/pygtkcal（単一実行ファイル）

# 一般ユーザー（root 不要、~/.local に入る）
make install                      # -> ~/.local/{bin,share/...}

# システム全体
sudo make install                # -> /usr/local/{bin,share/...}
sudo make install PREFIX=/usr     # -> /usr/{bin,share/...}

# パッケージビルド（ebuild の src_install 等）
make install DESTDIR="${D}" PREFIX=/usr

# アンインストール / クリーン
make uninstall
make clean
```

インストールされるもの:

- 実行ファイル `pygtkcal`（`$(PREFIX)/bin`）
- `.desktop` ランチャー（app_id = `com.walbrix.calendar`）
- アイコン `pygtkcal.png`（`hicolor` の 128px。表示サイズはシェルがオートスケール）

`~/.local/bin` が PATH に無い場合は通しておいてください。

## ライセンス

このプロジェクトは MIT ライセンスの下で公開されています。詳細は [LICENSE](LICENSE) ファイルを参照してください。
