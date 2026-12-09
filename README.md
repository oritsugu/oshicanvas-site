# 推しキャンバス / OshiCanvas 公開サイト

## ドメイン（2026-12-09）

正規URLは https://oshicanvas.oritsugu.com/ （英語 https://oshicanvas.oritsugu.com/en/ ）。リポジトリ `oritsugu/oshicanvas-site`、GitHub Pages は `main` / から配信し、今後の編集はこのリポジトリを唯一の元とする。公開済みアプリとApp Store Connectが旧URLを参照しているため、https://sengoku-souroku.github.io/oshicanvas-site/ 配下の旧ページは変更せず公開を続ける。

内部記録の `docs/` は新リポジトリに含めない（旧リポジトリ `sengoku-souroku/oshicanvas-site` の履歴に保持）。以下の `docs/` へのリンクは旧リポジトリを参照する。

## ORITSUGU相互リンク（2026-12-08）

日英8ページの共通ヘッダーとフッターから https://oritsugu.com/ へ案内します。承認済み白抜きロゴを `assets/brand/oritsugu-horizontal-white.svg` に未改変で保持し、日英タグライン・製品の開発ブランド表記・12月8日のサイト開設告知を追加しました。共通メールは未開通のため掲載しません。製品サイトの既存URLとアプリ・販売設定は変更しません。

ナビ項目の追加に合わせ、現在は1199px以下で開閉メニューを使います。文字拡大時は製品名とボタンが重ならないよう行を折り返します。共通部品は引き続き `tools/site_layout.py` から生成してください。

v1.1.0公式サイトは2026-12-08に公開済み（公開merge `5e242a5`、日英43ファイル一致）。アプリ公開版実機受入9 PASS・0 FAIL・1 N/A。Pro購入済みユーザーの権利保持は未検証。[公開・検証記録](https://github.com/sengoku-souroku/oshicanvas-site/blob/main/docs/v1.1-publication.md)、[以前のSafari受入](https://github.com/sengoku-souroku/oshicanvas-site/blob/main/docs/v1.1-local-review.md)。

iPhone向け記録アプリの紹介・Support・Privacy Policyを運用する独立したGitHub Pagesリポジトリ。HTML/CSSのみで、フレームワーク、ビルド工程、JavaScript、外部フォント、広告、独自アクセス解析は使わない。既存のデザインと公開方法を維持する。

## 現在の公開状態（2026-12-02確認）

アプリ本体はApp Storeで配信中。ASCはREADY_FOR_DISTRIBUTION（旧フィールドREADY_FOR_SALE）、日本のavailable=true／AVAILABLEをread-only確認。ストア表示バージョンは1.0、対応Buildは17、App IDは6830176906。本体無料。正式な製品導線は https://apps.apple.com/app/id6830176906 （日英共通）。

ProはAPPROVED・NON_CONSUMABLE、日本を含む175地域が販売対象で、日本価格1,500円を確認。実際の決済テストは未実施。公開確認日とAppleが返す配信日時・販売設定日を分け、詳細を[公開記録](https://github.com/sengoku-souroku/oshicanvas-site/blob/main/docs/release-status-v1.0.md)に残す。アプリ／v1.1／Build／OTA／StoreKit／ASC販売設定は変更しない。

## 公開までの履歴

2026-11-29：v1.0.0初回公開予定仕様へ日英の文章を更新。推し別テーマ・自由な記録帳・対応端末の基本AI3機能を紹介し、旧「画像入力はPro必須」「3カテゴリーのみ」の説明を解消した。アプリ側のAI紹介監査 `0e2a285` を参照。**当時の公開判断はNO-GO、一般提供は未開始だった。現在の公開状態は上記に分けて記録する。**

2026-12-01：画像中心の日本語・英語トップを `03191bc0835e0d4657d9efff879ca5e53ebd2adc` で公開。アプリ1.0.0 (Build 17) とProは同日提出・審査待ちとのユーザー報告で、承認・一般公開とは扱わない。Notionの記録は別途更新済みで、本作業から重複作成しない。

## 構成・URL

| 用途 | 日本語（既存の固定URL） | English |
| --- | --- | --- |
| Top / Marketing | https://sengoku-souroku.github.io/oshicanvas-site/ | https://sengoku-souroku.github.io/oshicanvas-site/en/ |
| Support | https://sengoku-souroku.github.io/oshicanvas-site/support/ | https://sengoku-souroku.github.io/oshicanvas-site/en/support/ |
| Privacy Policy | https://sengoku-souroku.github.io/oshicanvas-site/privacy/ | https://sengoku-souroku.github.io/oshicanvas-site/en/privacy/ |

各ページから同じ種類の別言語ページへ移動できる。既存3 URLを維持し、英語掲載には英語URLも利用可能。アプリ設定やASC入力は本サイト更新で変更しない。

`index.html`、`support/index.html`、`privacy/index.html` と `en/` の同等3ページを、共通の `styles.css` で表示する。`.nojekyll` を維持する。トップには実際のiPhone画面を使った販促画像を日英各8枚掲載する。

### ヘッダー・フッターの共通管理

ナビゲーションの生成元は `tools/site_layout.py`。ホーム・機能紹介・Free / Pro・データ保存・サポート・プライバシー・同じ種類の別言語ページへのリンクを6ページへ共通出力する。ロゴは各言語のトップへ戻り、フッターにはApp Storeへの入口も設ける。HTML内の `shared:header` / `shared:footer` 範囲を直接編集しない。

```powershell
python tools/site_layout.py
python tools/site_layout.py --check
python tests/check_site.py
```

生成済みHTMLもコミットするため、GitHub Pagesの配信方法やビルド設定は変わらない。ページ追加時は生成元のページ一覧・翻訳ラベルを更新し、そのページにも同じマーカーを配置する。相対URLと現在地・言語リンクを生成時に解決するため、JavaScriptや通信の成功にナビ表示を依存させない。

幅1199px以下はHTML標準の `details` / `summary` による開閉メニュー、それより広い画面は横並びナビ。メニューはヘッダー内で開き（ヘッダーは固定表示のため、開いたメニューは画面の高さに収まるよう内部でスクロールする）、背景の操作禁止やフォーカストラップは作らない。Tabで移動し、メニューボタンのEnter / Spaceで開閉できる。閉じたメニュー内のリンクはキーボード・アクセシビリティツリーから隠れる。Escapeやメニュー外クリックによる自動閉じは実装していない。ボタンを再操作して閉じる標準の開閉部品として扱う。

### ページ内ナビゲーションと操作画像（JavaScriptなし）

- ヘッダーは `position: sticky` で常に上端に残る。`scroll-padding-top` をヘッダーの高さ（1199px以下でメニューを開いている間はメニュー分も）に合わせ、目次やリンクで移動した見出しがヘッダーの下に隠れない。
- 「TOPへ戻る」（`.to-top`、`#top` へのリンク）は全8ページのフッター直後に生成する。表示開始位置は `.to-top-track` の `top`（現在は `max(170vh,1200px)`）で、それより上では画面外にある。
- 使い方・サポート・プライバシーは、本文中の `<nav class="contents">` が目次の元になる。1100px以上では右側に固定表示する目次、それ未満では `shared:toc` 範囲に生成する開閉式の目次（`details`）になる。目次を編集するときは `nav.contents` 側だけを直して生成し直す。
- 読んでいる節の目次ハイライトは、CSSのスクロール連動アニメーション（`animation-timeline`）で行い、`styles.css` の `generated:toc-spy` 範囲に生成する。未対応のブラウザでは、目次で移動した節だけが強調される（`:target`）。
- 使い方の操作画像は `tools/guide_shots.json` が掲載元。節のキー（`start` / `tickets` / `multi` など、`<!-- shots:KEY -->` の範囲）ごとに、拡張子なしの画像パス（`{lang}` が ja / en に置き換わる）、日英の代替テキストと説明、任意の手順番号を書く。PNGとWebPの両方がある画像だけを出力するため、未登録の画像に空の枠や「準備中」は出ない。表示は遅延読み込みで、PCでは横に並び、スマートフォンでは縦に並ぶ。タップ／クリックで拡大表示（`:target`）になり、「閉じる」・背景・ブラウザの戻るで元の位置に戻る。JavaScriptがないため、Escキーでは閉じない。

### 2026-12-02 共通ナビゲーション検証

- `python tests/check_site.py`：9/9 PASS。生成物の一致、6ページの全内部リンク・アンカー・対応言語ページ、App Store URL、日英Privacy目次の番号重複解消を確認。
- ローカルChromeの同一オリジンiframeで、6ページ × 320 / 390 / 430 / 1001 / 1440 CSS pxの30ケースを検証。横幅超過なし、ロゴとボタンの重なりなし、広い画面は1行ナビ。狭い画面では開閉後のナビが本文に重ならず、ナビ・フッター・メニューボタンは44×44 CSS px以上。
- Chromeの320pxレスポンシブ表示で、日英のメニューとPrivacy目次、日本語フッターを目視確認。Spaceで閉じ、Enterで開き、Tabで最初のリンクへ移動するフォーカス枠を確認。キーボードで日本語トップ→Support、メニューから日本語Support→英語Support→英語トップのFree / Pro、英語Privacy→日本語Privacy、ロゴから日本語トップの実遷移を確認。Free / Proは最終的な対象要素の表示位置が画面上端（0px）であることも確認。
- ブラウザのアクセシビリティツリーでラベル付きの開閉ボタン・ナビゲーション・現在地・言語リンクを確認。**実際のiPhone Safari、VoiceOverによる読み上げ、Safariのハードウェアキーボード操作は未確認**。Chromeの結果を実機PASSへ読み替えない。Safariではメニューの開閉・読み上げ・下層ページからの機能/料金への移動だけを限定確認すればよい。
- Hero画像・公式App Storeバッジのファイルと販促用の本文、Support / Privacy本文は維持。Privacy目次のリンク文字から手入力番号だけを除き、`ol` の意味と各節の見出し・本文は変更しない。

`assets/screens/{ja,en}/` の原寸PNG（1206×2622）は保持し、同寸のWebPを `picture` から優先配信する。未対応時はPNGへフォールバック。Heroは優先読み込み、下部7枚は遅延読み込み。WebPは元PNGからSharpの品質90・effort 6で作成し、構図や表示内容を変更していない（v1.1の06だけは、同じlibwebpをPillowから品質90・method 6で使って作成）。更新する際はPNGと対応WebPの両方を更新する。プレビューJPGは内部確認用でトップからは読み込まない。

画像8枚の容量は日本語12,828,715→1,297,264 bytes（89.9%減）、英語12,819,697→1,265,820 bytes（90.1%減）。これは画像ファイルの合計であり、初回表示の通信量や全端末での速度を保証する値ではない。

## 仕様・Privacyの根拠

- Freeは推し1件・記録帳3冊、基本AI3機能・基本OCR・外観・バックアップ。基本AIはiOS26+のApple Intelligence対応・有効・モデル準備済み環境、日本語/英語を前提とする。Pro購入だけでは非対応端末でAIを使えない。
- Proは買い切り。推し/記録帳の上限解除・専用項目・最大5枚のHero画像。地域別価格は購入画面で確認する。未完成の画像AI精度を保証しない。
- 提案→確認/編集→明示保存を区別。基本OCRにApple Intelligenceは不要。Proの追加画像補助と非公開の診断画像AIは別で、後者を宣伝しない。
- 記録/写真/AIの端末内処理と、Expo Updates、Apple購入、OS準備、任意の共有/バックアップの通信を分ける。「データ収集なし」「完全オフライン」としない。
- 更新SDKのランダムなインストールID・更新失敗ID・起動エラー送信をアプリのソースで確認。[Expo Update申告ガイド](https://docs.expo.dev/eas-update/store-privacy-declarations/)と[ExpoのPrivacy説明](https://expo.dev/privacy-explained)を照合した。独自アカウント・広告SDK・IDを氏名等へ対応付けて送る経路はないが、無条件の匿名性は保証しない。
- サイトに独自追跡はないが、[GitHub Pagesは配信時のIPを記録する](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection)。メールの送受信・運営者のメール保持期間を実測したとは扱わない。

Expo分の想定App Privacy申告はDevice ID＝App Functionality + Analytics、Crash Data＝App Functionality、どちらもユーザーとの関連付けなし・トラッキングなし。**ASCの保存済み回答・公開ラベルは未確認**で、本サイト更新は申告完了を意味しない。問い合わせ運用等も含めた最終回答は運営者が確認する。今回ASC操作は行わない。

## 検証

```powershell
python tests/check_site.py
git diff --check
```

6ページの構造・内部リンク/アンカー/言語導線・HTTPS/mailto・ローカルCSS・スクリプト禁止・Free/AI/更新通信の整合・project siteパスのHTTPを確認する。トップの画像数・順番・PNG実寸・WebP代替・alt・読み込み指定も検証する。メール送信やASC操作は行わない。静的ファイルをそのまま配信するため別のビルドは不要。

ブラウザでは320/390/430pxのiPhone相当幅とデスクトップ幅で本文・ナビゲーション・目次・フッター、横スクロールを確認する。エミュレーションは実iPhone Safariの実機確認ではない。公開後は6ページとCSSを匿名GETし、HTTP200と原稿一致を確認する。

2026-12-01の修正前公開確認：`03191bc` のPages workflow `46630967560` はsuccess、6 HTML・CSS・18画像の計25ファイルはHTTP200・Git blob一致。今回のサイト側修正はWebP代替、44pxのナビゲーション領域、長文折り返し、言語リンク属性と検証の追従に限定。掲載本文・Free/Pro・AI条件・審査待ちの説明、PNG/JPG原本、Support/Privacy本文は維持した。静的検証6/6 PASS、ローカルブラウザは320/390/430/768/1440px×6ページの30ケースで画像欠落・縦横比崩れ・横はみ出しなし。言語/Support/Privacy/Homeの6遷移とキーボードの本文移動もPASS。実iPhone SafariとApple審査結果はこの検証に含めない。

## 既存の公開手順

1. `origin` が `sengoku-souroku/oshicanvas-site`、作業ツリーがclean、`main` と `origin/main` が一致することを確認して専用branchで編集する。
2. 差分・公開履歴・検証・モバイル表示を確認して、サイトだけローカルcommitする。
3. サイト公開の明示承認がある場合に限り、cleanな `main` へ `git merge --no-ff <branch>`、`git push origin main`。force pushしない。アプリrepoはpush/mergeしない。
4. 既存のPages設定 **Deploy from a branch → main → /(root)** を維持。新サイト・公開先は作らない。
5. Pages build/deployment成功と公開URLのHTTP/内容一致を確認する。push成功だけで公開成功とはしない。

commit/mergeには `OshiCanvas <oshicanvas@gmail.com>` を使い、global Git設定・過去の履歴は変更しない。アプリのソース・実ユーザーデータ・認証情報・審査個人連絡先は公開しない。サイトに運営者個人名を掲載しないという既存方針を維持する。
