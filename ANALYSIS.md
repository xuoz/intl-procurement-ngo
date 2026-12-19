# 分析・設計ドキュメント：`intl-procurement-and-ngo` スキル

国際機関等からの調達受託（国連・国際開発金融機関・日本のODA機関等）および国際NGO（INGO）・現地NGOとの協働に関する記事・実務ガイドライン・既存GitHubスキルの分析と、本リポジトリの構成検討の記録（2026年12月時点）。

---

## 1. 既存GitHubスキルの調査とギャップ分析

GitHub上で公開されている主要な Claude Skills / Agent Skills（`ComposioHQ/awesome-claude-skills`、`alirezarezvani/claude-skills`、単体公開スキル群、および [`xuoz/social-change`](https://github.com/xuoz/social-change)）を横断調査し、関連領域の既存スキルを比較した。

| 既存スキル／リポジトリ | 主な対象領域 | 優れている設計パターン | 国際機関受託・NGO協働における限界（ギャップ） |
|---|---|---|---|
| `alirezarezvani/claude-skills`（`commercial/rfp-responder`、`rootcastleco/rei-skills` 派生含む） | 民間B2B SaaS・ITのRFP応答、Shipley式提案 | 要件の `MANDATORY / WEIGHTED / NICE-TO-HAVE` 分類、実績の `STRONG / PARTIAL / GAP` 監査（架空実績の捏造禁止）、`BID / PARTNER-BID / NO-BID` 判定、`Context-First` 原則 | 民間商談前提であり、国際機関特有の**二重封筒制（Two-Envelope）失格規約**、**UNGM vs UNPP の2トラック分離**、**借入国政府PIU発注（世界銀行STEP）と機関本部調達の区別**、コンソーシアム／現地NGO連携の法務・間接費規定がない |
| `arunbalajiraju-proc/procurement-ai-assistant`（`rfp-drafting-skill`） | 発注者（バイヤー）側のRFx・SOW・評価基準起案 | `Understand → Classify → Identify Gaps → Draft → Challenge → Validate` の段階検証と人間承認ガードレール | バイヤー（調達側）視点に特化しており、受注者・実施パートナー側の参入戦略、JV／コンソーシアム組成、デューデリジェンス突破の手順がない |
| `littlelingo/rfps-toolset`（`start-rfp` 等） | 提案書作成パイプライン・文書同期 | 案件種別（RFP/RFI/RFQ）の初期固定と状態管理 | 外部専用CLIツール群への依存が強く、ポータブルな知識・判断スキルとして単体動作しない |
| `cameleonh/grant-writing-assistant` 等 | 学術・財団向けの助成金（Grant）申請書作成 | 公開可能なテンプレートと `.private/` 組織固有情報の分離 | 研究助成（Grant）中心であり、技術提案と価格提案の総合評価（QCBS）、LTA（長期契約）、HACT財務審査、PSEAH（性的搾取・虐待・ハラスメント防止）などの開発・人道セクター実務を欠く |
| [`xuoz/social-change`](https://github.com/xuoz/social-change)（`social-change-and-enterprise`） | 社会変革プロジェクト、社会的企業、NPO、アドボカシー | **段階的開示（Progressive Disclosure）**、最初の3問による診断、行動理論の選択表、ステージゲート（0〜5）、数値・時点根拠の明示、実務テンプレート集 | 社会事業・ムーブメントの立ち上げと国内制度（休眠預金・PFS等）に強みがある一方、**国際機関入札（UNGM/STEP/JICA公示）** や **INGO／現地NGOとの国際コンソーシアム・Sub-award実務** は対象外 |

### 結論（空白領域）
GitHub上の既存スキルは「民間B2BのRFP応答」「発注者側の調達文書作成」「学術グラント執筆」に分断されており、**「国際機関・ODAからの受託（商用調達＋パートナーシップ枠）」と「INGO・現地NGOとの協働（コンソーシアム組成・現地実装・コンプライアンス）」を一気通貫で扱うスキルは存在しない**。実務では、単体で受託要件（現地実績・言語・コミュニティ信頼・監査年数）を満たせない企業・スタートアップ・研究機関と、技術・デジタル基盤・民間資金連携を求めるNGOが**補完的に組む（Partner-Bid / Co-Creation）**ことで初めて勝機が生まれるため、両者を統合した双方向スキルを設計する価値が極めて高い。

---

## 2. 関連記事・一次情報・実務ガイドラインの分析から見えた7つの核心論点

国連調達統計（ASR）・UNGM／UNPP公式ハンドブック・世界銀行IPF調達規則・JICA／外務省／JETRO公開資料・JANIC／ICVA／Humentum等のガイドラインおよび実務記事の分析から、スキルに必ず組み込むべき7つの構造的論点を抽出した。

### ① 「商用調達トラック」と「実施パートナー（CSO/NGO）トラック」の混同
国際機関との契約には全く異なる2つの法務・ポータル系統がある。
- **商用調達（Procurement）**：`UNGM`（およびUNDP `Quantum`、国連事務局 `Ariba`、`UNOPS eSourcing` 等）、世界銀行 `Vendor Portal`（法人調達）および `STEP`（借入国政府PIU発注）、JICA `コンサルタント等契約`。営利企業・コンサル・大学・NGOいずれも応札可能で、対価（Fee / Margin）の計上が認められる。
- **実施パートナー／補助金（Implementing Partner / Grant）**：国連 `UNPP`（UN Partner Portal：UNHCR、UNICEF、WFP、UNFPA、IOM等が共用）、外務省 `日本NGO連携無償資金協力（N連）` 等。原則として**非営利団体（CSO/NGO）限定**であり、実費精算＋厳格な間接費上限（例：国連IPの本部サポート費は原則7%上限、外務省N連の一般管理費は原則5%・拡充要件達成時10%等）が課される。営利企業がこの枠に参画するには、NGOをプライムとする技術ベンダー契約か、官民連携枠（`JICA Biz` 等）を選ぶ必要がある。

### ② 日本企業・団体の国際機関受注ギャップと突破口（LTA・イノベーション枠・現地連携）
- 国連全体の年間調達額は約250〜300億米ドル規模（途上国・新興国サプライヤー比率が6割超）であるのに対し、日本企業の直接受注シェアは拠出金比率に比べて著しく低い水準にとどまってきた。
- 実務記事・外務省／JETRO事例が一貫して指摘する敗因は、①公示が出てから動く（TOR策定前のRFI/EOI・マーケットサウンディング不参加）、②単発案件への高コスト応札（2〜5年有効で他国連機関も相乗り〈Piggybacking〉できる **LTA：Long-Term Agreement** を狙っていない）、③現地ラストワンマイル実装力の欠如（現地NGOやローカル企業とのコンソーシアム不在）、④二重封筒制や必須様式での形式失格である。
- スタートアップや新規参入企業にとっては、いきなり大型RFPを狙うより、**国連イノベーション枠**（UNICEF Venture Fund、WFP Innovation Accelerator、UNDP Accelerator Labs等）、**少額調達（RFQ / 世界銀行CQS）**、または **JICA Biz（ニーズ確認調査→ビジネス化実証事業）** で現地エビデンスを作ってから国際機関・MDB案件へ接続する「踏み石（Stepping-Stone）戦略」が最も再現性が高い。

### ③ 2025〜2026年の調達ルール大転換：最低価格偏重から「非価格評価（Rated Criteria）・持続可能性」へ
- **世界銀行 IPF調達規則（第6版：2025年3月発効、第7版：2025年9月改訂）** により、国際競争調達において品質・持続可能性・イノベーション・現地社会経済への貢献などの非価格要素を点数化する **Rated Criteria（総合評価）** が主流化した。ADB・AfDB等のMDBsでも同様に、気候変動適応・脱炭素・ジェンダー・現地SME／CSO参画（2026年MDB Sustainable Procurement Forum重点テーマ）が評価項目に組み込まれている。
- 単なる「安価な労働力としての現地NGO下請け」ではなく、**現地パートナーの専門性・当事者性・持続可能性を技術提案書の得点源（Win-Theme）として設計すること**が勝敗を分ける。

### ④ 2025〜2026年の二国間援助環境の変化と資金ポートフォリオの再編
- 2025〜2026年にかけて欧米二国間ドナー（米国USAID再編や欧州ODA予算の引き締め等）の資金変動が大きくなった結果、INGO・現地NGO・開発テック企業の双方が、**多国間開発銀行（世界銀行・ADB・AfDB）**、**気候変動基金（GCF・Adaptation Fund・GCA）**、**グローバル保健基金（Global Fund PR/SR調達）**、および **民間企業×NGOの共同事業・ブレンデッドファイナンス** へと急速に軸足を移している。

### ⑤ NGO協働における「下請け扱い」の失敗とローカライゼーション（Grand Bargain）
- JANIC『企業とNGOの連携ガイドライン（第5版）』やAustinの協働連続体（慈善的→取引的→統合的→変革的）、および人道・開発分野の **Grand Bargain（ローカライゼーション目標：現地・国内アクターへの直接的資金配分と公平な間接費負担）** が示す通り、企業・INGOが現地NGOを「安価なフィールド調査員」として扱い間接費（Overhead）を認めない設計は、離反・品質崩壊・ドナー審査での減点を招く。
- 共同企業体（JV／Consortium）、元請・下請（Prime / Sub-contractor）、助成再配分（Prime / Sub-awardee）、覚書ベースの共同実証（MoU / Co-creation）の**4つの契約形態**を、知的財産権（IP）・連帯責任・間接費配分・コンプライアンス責任の観点から使い分ける必要がある。

### ⑥ コンプライアンス・セーフガーディング（PSEAH・HACT・DD相互承認）が事実上の参入資格
- 国連・INGOとの協働では、技術力以前に以下のゲートで足切りされる。
  - **PSEAH（性的搾取・虐待・ハラスメントからの保護）**：UNPP共通の **PSEA 8コア基準（8 Core Standards）** 自己評価・検証。基準8（是正措置）不適合は即時契約不可、1〜7基準のみ適合の場合は能力強化実施計画（`CSIP`）が必須（UNHCR Partnership Handbook 2025）。
  - **HACT（Harmonized Approach to Cash Transfers、2025年2月TOR調和改訂）**：Micro Assessmentのリスク判定（Low / Moderate / Significant / High）により、前払（Direct Cash Transfer）か立替精算（Reimbursement）か直接支払（Direct Payment）かが決まる。立替精算になると運転資金不足で事業が止まるリスクがある。
  - **デューデリジェンス負担の軽減（2025〜2026年の新潮流）**：Humentumの **Due Diligence Passporting** や、2026年3月に主要6国際NGOが署名した **Mutualisation for Localisation Initiative（現地パートナーDDの相互承認協定）** など、一度の審査を複数ドナー・INGO間で再利用できる仕組みの活用が実務上の鍵となっている。

### ⑦ 日本のODA・公的支援スキームとの戦略的接続（2026年時点の確認事項）
日本拠点の企業・スタートアップ・大学・NGOには、国際機関・海外展開への強力な「橋渡し制度」があるが、制度間の重複禁止と発展接続ルールを正確に押さえる必要がある。
- **JICA 中小企業・SDGsビジネス支援事業（JICA Biz、2026年度公示基準）**：
  - ニーズ確認調査：調査支援経費上限 **1,500万円（税別）**、最長 **12か月**。
  - ビジネス化実証事業：調査支援経費上限 **4,000万円（税別）**、最長 **2年6か月**。
  - 実務上の重要条件（2026年度制度説明資料）：成果品（ビジネスプラン・ロジックモデル）の知財権は採択企業に帰属するが**JICAが無償利用権を保有**。渡航時は治療・救援費用 **5,000万円以上** の海外旅行保険等が原則必須。「政府機関等のサイバーセキュリティ対策のための統一基準群」準拠と書面提出義務。
- **JICA コンサルタント等契約（業務実施契約・企画競争、2026年改訂ガイドライン）**：
  - 全省庁統一資格＋JICA団体情報登録が基本。単体で類似業務実績が足りない企業・スタートアップ・NGOは、**共同企業体（JV）結成** または **「補強」制度** によって開発コンサルタント企業と組むのが定石。
- **JICA 草の根技術協力事業（2025〜2026年度募集要項）**：
  - 草の根協力支援型（上限 **1,000万円**）、草の根パートナー型（通常上限 **1億円** に加え、初挑戦代表団体や共同事業体が使いやすい **「上限3,000万円枠」** を設定）。共同事業体の場合、過去5年間の途上国活動実績（2年以上）は構成団体のうち少なくとも1団体が満たせば応募可能。
- **外務省 日本NGO連携無償資金協力（N連：令和6〜8年度実施要領）**：
  - 7事業形態（開発協力事業、NGOパートナーシップ事業、災害等復旧・復興支援事業等）。基本枠上限 **5,000万円**（優遇措置対象等で最大 **1億円**）、ただし申請団体の過去2年平均年間総収入（初回申請は公的資金を除く自己収入）を大きく超える供与は原則不可。一般管理費は原則5%（要件達成団体の拡充申請により引き上げ可）。
  - **JICA草の根との接続**：草の根技術協力と同じ事業を別地域で横展開する申請は不可だが、**草の根の成果・効果をN連で発展・強化させる事業は対象**となる。

---

## 3. リポジトリ・スキル構成の比較検討と設計決定

作成にあたり、以下の3つの構成案を比較検討した。

| 構成案 | 概要 | メリット | デメリット | 採否 |
|---|---|---|---|---|
| **案A：単一長大ファイル型** | `SKILL.md` 1ファイルに全機関・全手順・テンプレートを記述 | ファイル移動がない | コンテキストウィンドウを常時圧迫し（1万語超）、相談に関係ない機関の規則がノイズになる | 不採用 |
| **案B：機関別マイクロスキル分割型** | `un-procurement`、`mdb-bidding`、`japan-oda`、`ngo-partnership` の4スキルに分割 | 個別スキルが小さい | 実務で最も重要な**「どの機関・どの枠を使い、どのNGOとどう組むか」の横断比較・踏み石設計**でスキル間の分断が起きる | 不採用 |
| **案C：段階的開示＋決定論スクリプト＋マルチエージェント対応パッケージ型** | [`xuoz/social-change`](https://github.com/xuoz/social-change) の段階的開示（`SKILL.md`＋番号付き `references/`＋`case-library`＋`templates`）を継承しつつ、**永続コンテキスト対応・計算／監査用Pythonスクリプト・マルチエージェント導入基盤**を追加 | `SKILL.md` を軽量（約120行）に保ちつつ横断戦略を設計でき、計算ミス・形式失格をコードで防ぎ、Claude Code / Claude.ai / Antigravity / Codex すべてに即導入できる | スクリプトと複数ファイルの整合性検証が必要（→ `scripts/validate_skill.py` で自動検証） | **採用** |

### [`xuoz/social-change`](https://github.com/xuoz/social-change) からの継承点と5つの進化点

1. **段階的開示（Progressive Disclosure）の継承**：
   - `SKILL.md` には「組織コンテキスト確認」「最初の4問」「6つの参入・協働ルート選択表」「ステージゲート（0〜5）」「参照ファイルの地図」「出力原則・誤用防止ガードレール」のみを配置し、機関別・実務別の詳細は `references/00〜06` に分離した。
2. **進化①：双方向ペルソナ設計（企業・スタートアップ・研究機関 ⇄ INGO・現地NGO）**：
   - 民間側からの「国際機関入札＋現地NGOパートナー開拓」と、NGO側からの「UNPP／N連／サブグラント獲得＋民間技術・資金連携」の双方を同一フレームワーク表の表裏として設計した。
3. **進化②：永続コンテキスト（Context-First パターン）の導入**：
   - 案件ごとに毎回ゼロから質問する無駄を省くため、作業ディレクトリに `org-partner-context.md`（法人格、監査済売上3年分、保有登録ID〈UNGM/UNPP/STEP/全省庁統一資格〉、実績ライブラリ、PSEA/HACT状況）があれば先に読み込み、未整備なら初回に生成を提案する仕組みを組み込んだ。
4. **進化③：決定論的ヘルパースクリプト（`skills/.../scripts/`）の同梱**：
   - LLMの暗算ミスや見落としが致命傷になる2領域を標準ライブラリのみのPython CLIとして実装した。
     - `bid_scorer.py`：QCBS（技術点×価格点：国連・世銀・JICA方式）の総合点シミュレーション、逆転に必要な最低技術点・上限価格の算出、財務適格性（売上倍率）チェック、Shipley式 `BID / PARTNER-BID / NO-BID` 判定。
     - `proposal_lint.py`：技術提案書ドラフトへの**価格情報混入（二重封筒制の一発失格要因）**、未検証主張タグ、間接費率上限超過などを自動検査するリンター。
5. **進化④：マルチエージェント・ワンコマンド導入基盤**：
   - `.claude-plugin/marketplace.json`（Claude Code プラグインマーケットプレイス対応）、`scripts/install.sh`（Claude Code `~/.claude/skills`、Antigravity `~/.gemini/skills` および `.agents/skills`、Codex `.codex/skills`、Claude.aiアップロード用ZIP生成に対応）、`scripts/validate_skill.py`（フロントマター・リンク切れ・行数バジェットの自動検証）を同梱した。

---

## 4. 最終ディレクトリ構成

```text
intl-procurement-ngo/
├── README.md                                     # 概要、対応AIツール別の導入方法、スクリプトの使い方
├── ANALYSIS.md                                   # 本ドキュメント（記事・既存スキル分析、構成設計、制度確認記録）
├── LICENSE                                       # MIT License
├── .claude-plugin/
│   └── marketplace.json                          # Claude Code マーケットプレイス定義
├── scripts/
│   ├── install.sh                                # マルチエージェント対応インストーラ＆Claude.ai用ZIP生成
│   └── validate_skill.py                         # スキル構造・フロントマター・相対リンク検証スクリプト
└── skills/
    └── intl-procurement-and-ngo/
        ├── SKILL.md                              # エントリポイント（最初の4問、6ルート選択、ステージ0〜5、原則と禁止事項）
        ├── scripts/
        │   ├── bid_scorer.py                     # QCBS総合評価シミュレータ＆Bid / Partner-Bid / No-Bid判定CLI
        │   └── proposal_lint.py                  # 二重封筒（価格混入）・間接費上限・必須宣言チェックCLI
        └── references/
            ├── 00-playbook.md                    # ステージ0〜5の詳細手順・通過基準・最初の90日プラン・組織プロファイル
            ├── 01-un-procurement-and-unpp.md     # 国連2トラック（UNGM商用調達 vs UNPP実施パートナー）、LTA、イノベーション枠
            ├── 02-mdbs-and-global-funds.md       # 世界銀行(STEP/IPF第6・7版)・ADB(CMS)・AfDB・GCF・Global Fund攻略
            ├── 03-japan-oda-and-bridges.md       # JICA(コンサル契約・JICA Biz・草の根)・外務省(N連・国際機関調達枠)・JETRO
            ├── 04-ngo-partnership-models.md      # 企業×INGO×現地NGO協働設計、JV/Consortium/Sub-award/Teaming契約・知財・間接費
            ├── 05-compliance-safeguarding.md     # DD相互承認・Passporting、PSEA 8基準、HACT審査、制裁・利益相反、データ保護
            ├── 06-proposal-budget-mel.md         # Shipley式提案書・TOR分解、二重封筒とQCBS価格戦略、間接費交渉、DAC6基準・MEL
            ├── case-library.md                   # 成功・失敗の類型別ケース集（7類型：踏み石参入、LTA、コンソーシアム、失敗反面教師）
            └── templates.md                      # 実務ワークシート＆チェックリスト14種
```

---

## 5. 免責と一次情報の確認ルール

- 各国際機関・ドナーの調達規則、閾値（Threshold）、間接費上限、公募スケジュールは改定される。本スキルの制度記載は **2026年12月時点** の公開一次情報（UNGM、UNPP、UNHCR Partnership Handbook 2025、UNDP HACT Policy 2025、World Bank IPF Procurement Regulations 6th/7th Edition 2025、JICA 2026年度公示資料、外務省 令和6〜8年度N連実施要領等）に基づく。
- 実際の応札・申請・契約締結にあたっては、必ず当該案件の最新の公示文書（RFP / ITB / RFQ / REOI / 企画競争説明書 / 実施要領）および法務・会計専門家の確認を優先すること。
