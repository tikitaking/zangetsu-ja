# Zangetsu Japanese-only extension index (unofficial)

Keiyoushi の Mihon v2 インデックスから全ソースの言語が ja の拡張だけを抽出します。多言語パッケージは除外。APK・JAR のURLと元の署名指紋を維持し、APKや漫画データは再配布しません。

## Zangetsu 登録用

Settings → Sources → Mihon → Add repository

- JSON: https://raw.githubusercontent.com/tikitaking/zangetsu-ja/main/index.json
- Protobuf (自動更新成功後): https://raw.githubusercontent.com/tikitaking/zangetsu-ja/main/index.pb

既存の全言語リポジトリやインストール済み拡張は自動削除されません。

## 更新

毎日 03:23 JST 頃（GitHub の混雑によって変動）、または Actions の Run workflow。署名指紋変更、スキーマ変更、大幅な件数減少などではコミットせず、前回のデータを維持。長期に活動がない公開リポジトリでは scheduled workflow が無効になる場合があります。

## 注意

非公式フィルタです。各配信元の権利・安全性を審査するものではありません。公式配信元を選び、利用規約・著作権を守ってください。

Upstream: https://github.com/keiyoushi/extensions / https://github.com/keiyoushi/extensions-source
