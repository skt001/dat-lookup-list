# dat-lookup-list

[English](README.md)

No-Intro 形式の DAT ファイル(XML)から、ゲーム名と SHA-1 の一覧を単体の HTML に変換します。各値に **Copy** と **Google** ボタンが付き、すばやく検索できます。

## 必要環境

- Python 3.8 以上(標準ライブラリのみ)

## 使い方

```
python dat2lookup.py DAT [-o OUTPUT]
```

- `DAT`: DAT ファイルのパス
- `-o, --output`: 出力 HTML のパス。省略時は DAT のパスの拡張子を `.html` に変えたもの。DAT 自体は上書きしません。

各 `<game>` について、ゲーム名と最初の `<rom>` の `sha1` を一覧にします。ページ上部にエントリ数を表示します。

## ライセンス

MIT。[LICENSE](LICENSE) を参照してください。
