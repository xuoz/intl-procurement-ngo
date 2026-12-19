# intl-procurement-ngo

国際機関・多国間開発銀行・日本のODA機関からの受託と、国際NGO（INGO）・現地NGOとの協働・コンソーシアム組成を一気通貫で支える AI エージェントスキル `intl-procurement-and-ngo` のリポジトリ。

民間企業・スタートアップ・開発コンサル・研究機関からの「国際機関調達への参入＋現地NGO／INGOパートナー開拓」を主軸にしつつ、NGO／NPO側の「国連UNPP・ODA資金・サブグラント獲得＋民間連携」にも双方向で対応する。

## できること

- **6つの参入・協働ルートの診断と踏み石設計**：国連商用調達（UNGM・LTA・イノベーション枠）、国連実施パートナー枠（UNPP）、開発金融機関・国際基金（世界銀行STEP・ADB CMS・AfDB・GCF・Global Fund）、日本のODAブリッジ枠（JICAコンサル契約・JICA Biz・草の根・外務省N連）、企業×NGOコンソーシアム応札、非入札の共同実証（PoC）から最適な順番を選ぶ。
- **ステージゲート（0〜5）管理**：適格性・財務GAP診断（ステージ0）から、上流調達計画の監視、コンソーシアム・Teaming Agreement締結、プロポーザル作成、PSEA/HACT審査と運転資金対策、MEL・LTA化（ステージ5）まで、段階ごとの成果物と通過基準を示す。立場別の「最初の90日プラン」つき。
- **対等で崩れないNGO協働・契約設計**：企業×INGO×現地NGOの3者補完設計、JV／Prime-Sub業務委託／Sub-award再配分／MoUの4契約類型の使い分け、Grand Bargain（ローカライゼーション）に沿った間接費配分、知財（Background/Foreground IP）と受益者データ保護。
- **コンプライアンス・セーフガーディング審査突破**：UNPP共通 **PSEA 8コア基準**（CSIP対応含む）、**HACT Micro Assessment** のリスク格付けと資金交付方式（前払 vs 立替精算）、デューデリジェンス相互承認（Passporting）、制裁照会・利益相反（上流TOR関与罠）の点検。
- **決定論Pythonスクリプト2種（標準ライブラリのみ）**：
  - `bid_scorer.py`：QCBS（技術×価格総合評価：80:20 / 70:30等）の総合点シミュレーション、逆転上限価格の算出、Go / Partner-Go / No-Go 判定。
  - `proposal_lint.py`：二重封筒制（Two-Envelope）の技術提案書への**価格・通貨表現混入（一発失格要因）**、未解決プレースホルダ、間接費上限超過の自動検査。
- **実務テンプレート14種 ＆ 事例7類型**：組織プロファイル（`org-partner-context.md`）、48時間Go/No-Goシート、TOR完全分解表、Teaming Agreement骨子、双方向DD票、PSEA点検表、HACT運転資金試算表など。

## 構成

```text
.
├── README.md                                     # 概要・導入手順・スクリプト利用例
├── ANALYSIS.md                                   # 関連記事・既存GitHubスキルの分析、構成設計の比較検討、制度確認記録
├── LICENSE                                       # MIT License
├── .claude-plugin/
│   └── marketplace.json                          # Claude Code マーケットプレイス定義
├── scripts/
│   ├── install.sh                                # Claude Code / Antigravity / Codex 導入 ＆ Claude.ai用ZIP生成
│   └── validate_skill.py                         # フロントマター・リンク整合性・構造の検証スクリプト
└── skills/
    └── intl-procurement-and-ngo/
        ├── SKILL.md                              # コンテキスト確認、最初の4問、6ルート選択、ステージゲート、禁止事項
        ├── scripts/
        │   ├── bid_scorer.py                     # QCBS総合評価シミュレータ ＆ Bid / Partner-Bid / No-Bid 判定CLI
        │   └── proposal_lint.py                  # 二重封筒（価格混入）・間接費上限・未検証記述チェックCLI
        └── references/
            ├── 00-playbook.md                    # ステージ0〜5の詳細手順・通過基準・最初の90日プラン
            ├── 01-un-procurement-and-unpp.md     # 国連2トラック（UNGM商用調達 vs UNPP実施パートナー）、LTA、イノベーション枠
            ├── 02-mdbs-and-global-funds.md       # 世界銀行(STEP/IPF第6・7版Rated Criteria)・ADB(CMS)・AfDB・GCF・Global Fund
            ├── 03-japan-oda-and-bridges.md       # JICA(コンサル契約・JICA Biz・草の根)・外務省(N連・国際機関調達支援)・JETRO
            ├── 04-ngo-partnership-models.md      # 企業×INGO×現地NGO協働モデル、JV/Sub-contract/Sub-award/Teaming契約
            ├── 05-compliance-safeguarding.md     # DD相互承認・Passporting、PSEA 8基準、HACT、制裁・利益相反、特権免除
            ├── 06-proposal-budget-mel.md         # Shipley式提案書、二重封筒とQCBS価格戦略、間接費設計、DAC6基準・MEL
            ├── case-library.md                   # 成功5類型（踏み石、LTA、3者JV、草の根→N連、国際基金）＋失敗反面教師2類型
            └── templates.md                      # 診断・Go/No-Go・TOR分解・Teaming協定・DD・PSEA・HACT・MELなど14種
```

背景にある関連記事・一次情報と既存GitHubスキルの比較分析、構成選定の理由は [ANALYSIS.md](ANALYSIS.md) を参照。

## インストール

クローン後、同梱の `scripts/install.sh` または手動コピーで導入できる。

```bash
git clone https://github.com/xuoz/intl-procurement-ngo.git ~/intl-procurement-ngo
```

### 1. Claude Code

**方法A：プラグインマーケットプレイス経由**
```text
/plugin marketplace add xuoz/intl-procurement-ngo
/plugin install intl-procurement-and-ngo@intl-procurement-ngo
```

**方法B：個人スキル（全プロジェクト共通）またはプロジェクト単位でコピー**
```bash
# 全プロジェクト共通（~/.claude/skills/）
~/intl-procurement-ngo/scripts/install.sh --claude

# 特定プロジェクトのみ（カレントの .claude/skills/）
~/intl-procurement-ngo/scripts/install.sh --project-claude
```

### 2. Google Antigravity / Gemini CLI / OpenAI Codex

```bash
# Antigravity / Gemini CLI グローバル（~/.gemini/skills/）
~/intl-procurement-ngo/scripts/install.sh --gemini

# ワークスペース共有（カレントの .agents/skills/）
~/intl-procurement-ngo/scripts/install.sh --agents

# OpenAI Codex（~/.codex/skills/）
~/intl-procurement-ngo/scripts/install.sh --codex
```

### 3. Claude.ai（Web / Desktop アップロード用 ZIP 生成）

```bash
~/intl-procurement-ngo/scripts/install.sh --zip
# dist/intl-procurement-and-ngo.zip が生成されるため、Claude.ai 設定の「Skills」からアップロードする
```

## 同梱スクリプトの単体実行例

### QCBS 総合点シミュレーション ＆ Go / Partner-Go / No-Go 判定

```bash
python3 skills/intl-procurement-and-ngo/scripts/bid_scorer.py \
  --tech-score 86 --price 420000 \
  --rival-tech 80 --rival-price 360000 \
  --tech-weight 0.80 --min-tech 70 \
  --fit-scores "4,4,4,5,5,3,5" \
  --turnover 800000 --required-turnover 1000000 --partner-closes-gaps
```

### 技術提案書ドラフトの二重封筒（価格混入）・間接費上限チェック

```bash
python3 skills/intl-procurement-and-ngo/scripts/proposal_lint.py \
  path/to/technical_proposal.md \
  --direct-cost 200000 --indirect-cost 14000 --max-indirect-pct 7.0
```

## 関連スキル

- 社会課題そのものの構造診断、逆算型 Theory of Change（ToC）、ソーシャルエンタープライズの単位経済性、国内非営利制度（休眠預金・PFS/SIB等）、アドボカシー戦略には [`xuoz/social-change`](https://github.com/xuoz/social-change) の `social-change-and-enterprise` スキルを併用できる。
- 国際シンポジウム、公開討論会、ステークホルダー会合の企画・運営には [`xuoz/claude`](https://github.com/xuoz/claude) の `academic-event-organizer` スキルを併用できる。

## 注意

- 各機関の調達規則・閾値・間接費上限・日本のODA公募条件（JICA Biz、草の根技術協力、外務省N連等）は **2026年12月時点** の確認に基づく。実際の応札・申請にあたっては必ず当該案件の最新の公示説明書・実施要領を一次情報で確認すること。
- 本スキルは法務・税務・会計監査の専門助言を代替するものではない。国際機関契約の特権免除・仲裁条項、JV連帯責任、現地課税（源泉税・VAT）等は必ず専門家と確認すること。
