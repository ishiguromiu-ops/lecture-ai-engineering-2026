# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
 # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }

```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`：E268CO08RBA75Q
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-11-30T12:30:05.470000+00:00 2026/11/30/[$LATEST]16450d7cf98a40f082c891b38c9a0ed2 Using model: us.amazon.nova-lite-v1:0
2026-11-30T12:30:08.416000+00:00 2026/11/30/[$LATEST]16450d7cf98a40f082c891b38c9a0ed2 Bedrock response: {"output": {"message": {"content": [{"text": "元気です！あなたはいかがですか？何かお手伝いできることはありますか？😊"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 4, "outputTokens": 23, "totalTokens": 27, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-11-30T12:30:08.431000+00:00 2026/11/30/[$LATEST]16450d7cf98a40f082c891b38c9a0ed2 REPORT RequestId: 0b07afb6-06f5-46d4-b964-f78e99984344    Duration: 4756.17 ms    Billed Duration: 5107 ms       Memory Size: 128 MB     Max Memory Used: 92 MB  Init Duration: 350.09 ms

```

- 気づき・疑問：
  - Terraformの設定ファイルを基に、36個ものリソースの構築計画が自動生成され、複数のAWSサービスを組み合わせたアプリを構築できることが印象的だった。
  - 調達業務の中でMicrosoft Foundryという名称を見聞きしたことがあったが、今回利用したAmazon Bedrockと類似の役割を担うサービスであることを知り、具体的にどのようなものなのかイメージできるようになった。
  - TerraformのPlanには非常に多くの設定項目が表示されていたため、自分でインフラを構築する場合、これらの設定をどのように記述するのか疑問に思った。調べたところ、Terraform Registryの公式リファレンスで設定可能な項目や必須・任意の区別を確認できることが分かった。一方で、どのサービスを組み合わせ、どのような設定や権限を与えるべきかを判断するためには、各サービスの仕組みや特性についての知識も必要だと感じた。


## 宿題

どこまで進んだか：発展３

### やったこと：

  - 基礎 ：ログによるアプリの動作確認、アプリの公開範囲の確認、各機能とAWSリソースの対応関係の確認、演習の実測値及び実際の業務利用を想定した月額推論費用の試算
  - 実装：フロントエンドのソースコードの変更（アプリタイトルの変更）、ビルドによる生成ファイルの変化の確認、Planの差分確認及び再デプロイ、各工程における公開画面の変化とチャット機能の動作確認、元の構成への復元及び差分の確認
  - 発展１：Gemini APIへ接続先を変更した。
  - 発展２：2-1では、Lambdaのバージョン管理及びエイリアスによる振分設定、カナリア検証の判断基準の設定、ログによる性能・回答品質の比較、切替え及び切り戻し、ドリフトの検知と解消の一連の作業を行った。その後2-2として、AIエージェントへの一連の作業の委任と報告に基づく承認・判断を行った。

### AI ツールを使った箇所と、自分で確かめた範囲：
#### 基礎

  - AIツールを使った箇所：
	  - ログの読み方、公開範囲の確認方法、AWSリソースの役割、料金体系について解説を受けた
	  - また、過去のエージェント演習のトークン消費量の調査及び解答の文章整理に利用した。
  - 自分で確かめたこと：
	  - AWSへの再ログイン、ログの再取得、シークレットウィンドウでのアクセス、Cognitoの設定ファイルの確認
	  - `terraform state list` によるリソース一覧の取得と公式ドキュメントの内容の確認
	  - AWS公式料金表の確認及び費用の計算

#### 実装

  - AIツールを使った箇所：
    - 変更対象のファイル・コードの特定、実行コマンドの提示、ビルドによるファイル名やHTMLの参照先の変更、Planの差分の意味についての解説を求めた
  - 自分で確かめたこと：
    - ソースコードの編集、ビルド、Planの確認、apply及び元の構成への復元
    - 各工程で公開中の画面をリロードして変更の有無を確認したほか、ビルド前後のJavaScriptのファイル名やHTMLの参照先を確認した。
    - 再デプロイ後のチャット機能の動作確認や、復元後にTerraform及びGit上で差分がないことの確認も自分で行った。
  
#### 発展１

  - GitHub CopilotにPythonコード及びTerraformの設定の変更と、デプロイ前のテストを任せた。
  - 変更後のコードはGitHub Copilotの解説も参考に確認した。Secrets ManagerへのAPIキーの登録、planの差分確認、apply、チャット画面及びログによる動作確認は自分で行った。

#### 発展２

 1. 2-1
  - AIツールを使った箇所：
    - ChatGPTに、Lambdaのバージョン管理及びエイリアスによる振分の仕組み、Terraformの設定内容、実行コマンド、Planの差分の意味についての解説を求めた。
    - CloudWatchログの集計、コールドスタートの有無を考慮した処理時間の集計を行わせた。
  - 自分で確かめたこと
    - Terraformの設定ファイルの編集、Planの確認、apply、Lambdaの呼び出し及びログの取得は自分で行った。
    - AIによる集計・分析結果を踏まえ、追加検証の実施及びGreenへの切替えを判断した。また、切替え後にチャット画面から実際に質問し、回答内容を確認した。
    - Blueへの切り戻しに要した時間の計測及び振分先の確認、AWS CLIによる意図的なドリフトの発生、Terraformによるドリフトの検知及び解消を自分で行った。

 2. 2-2
  - AIツールを使った箇所：
    - GitHub CopilotのAgentモードを使用し、ソースコード及びTerraformの設定ファイルの編集、Plan・apply、Lambdaの呼び出し、ログの取得・集計・分析、切替え又は切り戻しの提案までの一連の作業を行わせた。
  - 自分で確かめたこと：
    - Copilotに対して変更内容、カナリア検証の判断基準、承認手順及び禁止事項を指示した。
    - Copilotが生成したコマンドの内容を都度確認し、実行の可否を判断した。また、AWSアカウント、ソースコードの変更箇所及び実際のPlanの差分を自分でも確認した。
    - AIによるエラー対応が難航した際には作業手順の見直しを指示し、検証内容が不十分と考えた際には追加検証を指示した。
    - 3段階の承認ポイントにおいて、AIの報告を踏まえて自分で判断・承認を行った。切り戻し後についても、振分先、エラー件数及び生成の終了理由に関するAIの報告を確認し、作業の完了を判断した。


### 気づき・疑問：
#### 基礎

  - Web画面がインターネットに公開されていることと、アプリの機能を誰でも利用できることは別であると理解した。また、画面に新規登録ボタンがないことだけでなく、Cognito側でも新規登録が制限されていることを設定ファイルから確認する必要があると分かった。
  - リソース一覧を確認したところ、一つの役割に対して複数のリソースが対応していることが分かった。例えば、APIの入口という一つの機能についても、リクエストの受付、認証、処理先への接続などを複数のリソースが分担しており、それらが連携することで一連の動作が実現されていることを理解した。
  - 職場の利用状況を参考に推論費用を試算したところ、短い質問・回答のチャット利用の場合と、エージェントなどの利用を想定して入出力のトークン数が増えた場合とで利用料金の振れ幅が非常に大きいことが分かった。業務用のAIサービスの費用を見積もる際には、利用者数や質問回数だけでなく、実際の利用形態を把握し、それに応じたトークン消費量を見積もることや、用途に適したモデルを選択することが重要だと感じた。

#### 実装

  - ソースコードの変更後、ビルド後、apply後のそれぞれの段階で公開中の画面を確認したことで、ソースコードの変更、ビルド、デプロイがそれぞれ別の工程であり、applyを実行するまでは公開中のアプリに変更が反映されないことを実感できた。
  - 今回変更したのはタイトルを記述した1行だけだったが、ビルドによってJavaScriptのファイル名が変わり、直接編集していないHTMLファイルの参照先も自動的に更新された。一部のコードの変更でも、関連するファイルに変更が波及することが分かった。
  - 一部のコードを変更した場合でも、Terraform上では既存リソースの更新として扱われるものと、新規作成・削除として扱われるものがあることが分かった。Planを確認する際には、単に作成・更新・削除の件数を見るだけでなく、どのリソースがどのような方法で変更されるのか、その変更が意図したものかを慎重に確認する必要があると感じた。

#### 発展１

  - LLMの接続先を変更するだけでも、APIの仕様の違いに対応するためのコードの修正に加え、認証情報の管理方法やIAMの権限設定の変更が必要になることが分かった。
  - また、AIにコードの修正を任せる場合でも、実行するコマンドの意味や影響を理解し、変更内容の妥当性を人間が判断する必要があると感じた。特に、Terraformのplanを読むことで、コードの変更が実際のAWSリソースにどのような影響を与えるのかを確認できる点が有用だと感じた。

#### 発展２

  - AIエージェントに作業を委任しても、コマンドの実行ごとに承認を求められ、その内容を読み解いて安全性を判断する必要があったり、AIが生成したコマンド自体に誤りがあり、再試行や軌道修正にも付き合う必要があったりするなど、必ずしも人間の負担が軽減されるわけではないことを実感した。
  - 一方で、AIは設定した承認ルールを守っており、安全性の確保という観点では、こうした承認の仕組みの意義も理解できた。
  - 実務でAIエージェントを活用する場合には、読み取りや集計などのリスクの低い操作と、インフラの設定変更などの影響の大きい操作を区別し、人間による承認が必要な範囲を適切に設計することが、安全性と作業効率の両立につながるのではないかと考えた。
  - また、先に2-1を自分で実施していたからこそ、AIの操作の意味を理解し、誤りや検証の不足を指摘することができた。AIに作業を任せる場合にも、その作業に関する技術的な理解は必要であると感じた。

### 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：

#### 動作

  - 時刻：2026年11月30日21時30分08秒（日本時間、Bedrockから取得した回答のログ記録時）        
  - モデル：`us.amazon.nova-lite-v1:0`  
  - トークン数：入力4、出力23、合計27  
  - 実行時間：4756.17 ms（約4.76秒）
          
#### 公開範囲

  - 画面のURL：シークレットウィンドウからアクセスし、未ログインの状態でもログイン画面を表示できることを確認した。        
  - API：認証情報を付けずにcurlでリクエストを送信したところ、HTTP/2 401が返された。ログインしていない利用者はAIに質問できないことが確認できた。        
  - サインアップ：ログイン画面に新規アカウント登録機能がないことを確認した。また、`cognito.tf` において `allow_admin_create_user_only = true` と設定されており、管理者のみが利用者を登録できる仕組みとなっていることを確認した。

#### 構成

  `terraform state list` を実行し、各機能に対応する主要なリソースを確認した。

  |役割|対応する主要なリソース|
  |---|---|
  |画面の配信（CDN）|`aws_cloudfront_distribution.website`|
  |画面ファイルの保存|`aws_s3_bucket.website`、`aws_s3_object.frontend`、`aws_s3_object.index_html` など|
  |利用者の認証|`aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]`|
  |APIの入口|`aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_integration.chat_post` など|
  |アプリの処理|`aws_lambda_function.chat`|
  |回答の生成|回答生成はAmazon BedrockのNova Liteが行う。`aws_lambda_function.chat`がモデルを呼び出し、`aws_iam_role_policy.chat_lambda_bedrock`がモデルの呼出しに必要な権限の設定を行う。|
  |ログ|`aws_cloudwatch_log_group.chat_lambda`|
    
#### 月額試算

  職場の職員向けにサービスを提供する場合を想定し、以下の条件で試算した。

  -  月間質問回数：90 × 34.5 × 20 ＝ 62,100回
    - 利用者数：90人        
    - 1人当たりの1日の利用回数：34.5回（現在職場で利用している生成AIサービスの利用状況を参考に設定） 
    - 月間稼働日数：20日（平日のみ利用するものと仮定）       
  -  単価：入力単価＝0.06ドル／100万トークン、出力単価＝0.24ドル／100万トークン
    - モデルはAmazon Nova Liteを使用することを前提とする
    - リージョン：米国東部（バージニア北部、us-east-1 ）      
    - 為替レート：1ドル＝160円と仮定  
    
  1.  今回の演習の実測値に基づく試算
    1回当たりの入力を4トークン、出力を23トークンとする。
    月額推論費用： (4 × 0.06 ＋ 23 × 0.24) × 62,100 ÷ 1,000,000＝ 0.357696ドル（約57円）
      
  2. エージェントによる業務利用を想定した試算
    今回の演習では短い質問を1回送っただけであり、実際の業務利用と比較してトークン消費量が極めて少ない。今後、業務におけるAIエージェントの利用が増えることを想定し、過去の第5回のRAG・エージェント演習の実行ログを参考に、1回の利用当たりの累計入力を10,000トークン、累計出力を1,500トークンと仮定して追加の試算を行った。
    月額推論費用： (10,000 × 0.06 ＋ 1,500 × 0.24) × 62,100 ÷ 1,000,000＝ 59.616ドル（約9,539円）    
    注：トークン数は、過去のGeminiを用いた演習のトークン消費量を参考にした仮定であり、Nova Liteでのエージェント利用の実測値ではない。


### 実装 の記録

#### 変更したところと理由：
- `simplechat/frontend/src/App.jsx` を編集し、アプリのタイトルを「Bedrock LLM チャットボット」から「AI チャットボット」に変更した。
- 今回はデプロイについて学ぶ回であるため、フロントエンドの変更が公開中のアプリに反映されるまでの過程を確認したいと考えた。

#### plan の差分（最後の行と、変わるリソース）：
  Plan: 1 to add, 1 to change, 1 to destroy.

  ```
  # aws_s3_object.frontend["assets/index-C1RWwHfC.js"] will be created
  # aws_s3_object.frontend["assets/index-Y9S7VBKr.js"] will be destroyed
  # aws_s3_object.index_html will be updated in-place
  ```

#### 変更の前後の結果（同じ質問での違い）：
- ソースコードの変更後及びビルド後にそれぞれ画面をリロードしたときには公開中のアプリの画面に変化はなかったが、`terraform apply` の実行後に画面をリロードしたところ、アプリのタイトルが変更された。
- 変更後も質問に対する回答が正常に返ってきており、チャットアプリの基本機能が維持されていることを確認した。

#### 戻し方と、戻した結果：
- `git restore` でソースコードを元に戻し、再度 `npm run build`、`terraform plan`、`terraform apply` を実行した。
- 公開中のアプリのタイトルが元に戻ったことを確認した。
- 復元後に `terraform plan` を実行し、`No changes. Your infrastructure matches the configuration.` と表示された。
- `git status` でも `nothing to commit, working tree clean` と表示された。


### 発展1 の記録

#### 接続先と、使ったモデル：

  Gemini API（gemini-3.5-flash-lite）

#### API の仕様（認証・リクエストとレスポンスの形）：

  - リクエスト：POSTでJSONを送信する。会話履歴は contents、発言本文は parts に格納し、assistant を model に変換する。生成設定には generationConfig を用いる。
  - 認証：HTTPヘッダーの x-goog-api-key にAPIキーを指定する。
  - レスポンス：回答本文は candidates[0].content.parts[0].text、トークン使用量は usageMetadata から取得する。

#### API キーの渡し方：

  - Codespacesの環境変数 GEMINI_API_KEY に登録されていたAPIキーを、AWS CLIを用いてSecrets Managerに保存した。
  - TerraformではシークレットのARNのみをLambdaの環境変数に渡し、Lambdaの実行ロールに対象のシークレットに限定した secretsmanager:GetSecretValue の権限を付与した。

#### 観測した失敗と、その原因・修正の根拠：

  - 実装はGitHub Copilotを利用した。その際には、シークレットの存在確認は、AWS CLIの認証情報を利用できず失敗したため、自分のターミナルで認証状態を確認した上で再実行し、シークレットが存在しないことを確認して新規作成した。
  - Gemini APIへの直接接続及び再デプロイ後のチャットボットからの接続では、エラーは発生しなかった。

#### 動作の結果（Lambda のログなど）：

  - Plan：Plan: 0 to add, 2 to change, 0 to destroy.IAMポリシーとLambdaの変更内容を確認し、意図しないリソースの追加・削除がないことを確認してから適用した。
  - チャット画面から「桃太郎の話を3行で教えて」と質問し、回答が返ることを確認した。
  - ログから次のようなことを確認
    - Using model: gemini-3.5-flash-lite
    - 入力トークン数：9、出力トークン数：46、合計：55
    - Duration：2969.97 ms

#### 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

  - git restore --source=HEAD~1 でPythonコードとTerraformの設定を復元し、terraform.tfvarsのモデルIDも元に戻した。
  - Plan: 0 to add, 2 to change, 0 to destroy.IAMポリシーとLambdaの設定が元に戻ることを確認してからapplyした。
  - チャット画面から質問し、回答が返ることを確認した後、ログを取得し、Using modelがus.amazon.nova-lite-v1:0になっていることを確認した。

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

#### 2-1 判断の基準（Green を出す前に決めたもの）：

  -  エラーが０
  - 応答時間がBlueを下回る（コールドスタートを除く）
  - 回答が質問の内容から大きく外れない
  - greenの件数が３件未満なら呼び出しを30回追加する。

#### 2-1 Green の変更：

  - LLMのモデルをNova Lite（us.amazon.nova-lite-v1:0）からNova Micro（us.amazon.nova-micro-v1:0）に変更
  - カナリアの振分割合は10%

#### 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：

  - エイリアス化：　Plan: 3 to add, 3 to change, 2 to destroy.
  - カナリア：　Plan: 0 to add, 2 to change, 0 to destroy.
  - 切り替え：　Plan: 0 to add, 1 to change, 0 to destroy.
  - 切り戻し：　Plan: 0 to add, 1 to change, 0 to destroy.

#### 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：

  - 最初の30回の呼び出しではGreenが２件と、事前に設定した判断基準（３件）に達しなかったため、追加で30回の呼び出しを行った。
  - 合計60回の呼び出しについて、ログを集計した結果は以下のとおり。
  
    | 項目 | Blue（v1） | Green（v2） |
    |---|---:|---:|
    | モデル | Nova Lite | Nova Micro |
    | 呼び出し回数 | 56回 | 4回 |
    | 振分割合 | 93.3% | 6.7% |
    | エラー件数（ログ上） | 0件 | 0件 |
    | コールドスタート件数 | 1件 | 1件 |
    | 平均処理時間（コールドスタート除外） | 590.73 ms | 377.59 ms |
    | 平均出力トークン数 | 60.20 | 40.00 |

 - ログのバージョン番号、Using modelの記載から、バージョンごとに異なるモデルが呼び出されていることを確認した。
 - Greenの平均処理時間はBlueより36.1％短く、回答も質問への応答として大きく外れてはいなかった。

#### 2-1 切り替えたか、切り戻したか、その理由：

   事前に設定した判断基準を満たしたため、Greenへの全体切り替えを行った。

#### 2-1 切り戻しにかかった時間：
  - 13.890秒（time terraform apply day7.tfplan の real の値）
  - 切り戻し後に30回の呼び出しを行い、すべてバージョン1に振り分けられることを確認した。

#### 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
  - 今回は意図的に発生させたずれであるため、Terraformの設定を正しいものとして不一致を解消することとした。
  - ただし、実務では、障害対応等で緊急で実物の設定を変更する場合もあり、機械的にTerraformのコードに合わせることが適切とは限らず、個別の判断が必要になると考える。

#### 2-2 使った AI と、指示（貼り付け）：

  - 使ったAI：GitHub Copilot
  - 指示：
  ```
  simplechat の Lambda を、エイリアス live の重み付けで Blue/Green に切り替える作業を手伝ってください。
  作業するディレクトリは simplechat/terraform です。手順は lectures/07/problem.md の「2-1」と同じです。
  Green の変更：index.py の maxTokens を 512から 16 にする。現在のterraform.tfvarsのmodel_idはNova Microだが、出力上限の違いだけを検証するため、Nova Liteに設定する。

  判断の基準：エラーが 0 件、応答時間が Blue の 2 倍を超えない、回答が途中で切れない（ログの stopReason が max_tokens でない）。
  次のルールを必ず守ってください。
  - 次の 3 か所では作業を止めて報告し、私が「承認」と書くまで先に進まない
    1. Green を出す terraform apply の前（plan の結果を報告する）
    2. カナリアの確認のあと（バージョンごとの回数・エラー・応答時間を表にし、切り替えか切り戻しかを、理由とともに提案する）
    3. 切り替え（または切り戻し）の terraform apply の前
  - terraform apply には、私が承認した plan のファイルだけを渡す。-auto-approve は使わない
  - terraform destroy、terraform state のコマンド、force-unlock、AWS の設定の変更はしない
  - 変更してよいファイルは terraform.tfvars と、Green の変更に必要なファイルだけ
  - アカウント ID・メールアドレス・トークンを報告に書かない
  - 分からないこと、想定と違うことがあれば、推測で進めずに止めて質問する
```

#### 2-2 ① デプロイの報告と、自分の判断：

  - AIから、Planは0 to add, 2 to change, 0 to destroy.であり、変更対象はLambda関数とエイリアスのみで、削除・置換はないとの報告を受けた。
  - 自分でも、maxTokensが16に変更されていること、AWSアカウントが想定どおりであること、実際のPlanの内容がAIの報告と一致していることを確認した。
  - 意図した変更以外の変更がないと判断し、適用を承認した。

#### 2-2 ② カナリアの状況の報告と、自分の判断：

  - AIから、以下の検証結果の報告を受けた。

    | 項目 | Blue（v1） | Green（v3） |
    |---|---:|---:|
    | モデル | Nova Lite | Nova Lite |
    | maxTokens | 512 | 16 |
    | 呼び出し回数 | 27回 | 3回 |
    | エラー件数 | 0件 | 0件 |
    | コールドスタート件数 | 1件 | 1件 |
    | 平均処理時間（コールドスタート除外） | 631.41 ms | 369.15 ms |
    | end_turn | 27件 | 0件 |
    | max_tokens | 0件 | 3件 |

  - AIは、エラー件数と処理時間の基準は満たしているものの、Greenの回答が全件で出力上限に達しているため、Blueへの切り戻しを提案した。
  - この提案は妥当と考えたが、承認前に、Greenの全3件の回答本文と、呼び出し件数及びCloudWatchのREPORT件数の一致を追加確認するよう指示した。
  - 追加報告では、Greenの回答は全件で同じ文章の途中で終了しており、呼び出し件数とREPORT件数も一致していた。事前に設定した判断基準を満たしていないことを確認し、切り戻しを承認した。

#### 2-2 ③ 切り替えの報告と、自分の判断：

  - AIから、切り戻し用のPlanは0 to add, 1 to change, 0 to destroy.であり、エイリアスの主バージョンを1に維持したまま、Green v3への10%の振分を解除するとの報告を受けた。
  - 自分でもPlanの内容を確認し、意図した振分設定のみが削除されることを確かめた上で、適用を承認した。
  - 適用後、AIから、30回すべての呼び出しがv1に振り分けられ、エラーは0件、stopReasonも全件でend_turnであったとの報告を受けた。切り戻しが正常に完了し、回答の打切りも解消されたと判断した。

#### 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：
  - AIが躓いた点
    - AWSの認証エラーによりPlanの作成に失敗した。AIは作業ディレクトリやコマンドの記述を変更して再試行したが、なかなか解決できなかったため、自分でAWSの認証を行うとともに、作業ディレクトリの確認、認証の確認、Planの作成、結果の分析を分けて実行するよう指示した。
    - 一度解消したAWSの認証エラーが、terraform outputの実行時に再発した。AIはAWS_PROFILEの指定漏れに気づき、プロファイルを明示して再実行した。自分は修正されたコマンドの内容を確認し、実行を許可した。
    - 複数行のJSONに対応していない集計コードや、CloudWatchのフィルター指定の誤りによってエラーが発生した。AIは一時ファイルの内容を確認して集計コードを修正したり、ログの取得コマンドを修正して再取得・再集計したりすることで対応した。これらについては、AIが自力で解決できるかを確認するため、具体的な修正方法は指示せず、コマンドの安全性を確認しながら見守った。
  - AIがうまく対応した点
    - 2-1で自分が行ったコールドスタートを除外した処理時間の比較等については、AIも自ら実施することができた。また、事前に設定した判断基準に従って適切な切り戻しの提案を行い、3段階の承認ルールも遵守していた。確認した範囲では、無断でApplyを実行するなどのルール違反はなかった。
  - 2-1と比較すると、AIが生成するコマンドは複雑で、エラーによる再試行も多かった。また、個々のコマンドについて実行許可を求められるため、人間による確認作業が非常に多かった。

## 片付け


- 片付けの状況：済
- `terraform destroy` の最後の行：Destroy complete! Resources: 37 destroyed.
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：バケット simplechat-tfstate-xxxxxxxxxxxxx-us-east-1 を削除しました。
- 発展1で作成したSecrets Managerのシークレットについても削除を実行した。
- AWSマネジメントコンソール及びAWS CLIを用いて、今回作成したリソースが残っていないことを確認した。