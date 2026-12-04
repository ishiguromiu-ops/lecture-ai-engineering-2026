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

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->


- どこまで進んだか：発展１
- やったこと：
  - 基礎 ：ログによるアプリの動作確認、アプリの公開範囲の確認、各機能とAWSリソースの対応関係の確認、演習の実測値及び実際の業務利用を想定した月額推論費用の試算
  - 実装：フロントエンドのソースコードの変更（アプリタイトルの変更）、ビルドによる生成ファイルの変化の確認、Planの差分確認及び再デプロイ、各工程における公開画面の変化とチャット機能の動作確認、元の構成への復元及び差分の確認
  - 発展１：Gemini APIへ接続先を変更した。
            
- AI ツールを使った箇所と、自分で確かめた範囲：
  - 基礎
    - AIツールを使った箇所：
	    - ログの読み方、公開範囲の確認方法、AWSリソースの役割、料金体系について解説を受けた
	    - また、過去のエージェント演習のトークン消費量の調査及び解答の文章整理に利用した。
    - 自分で確かめたこと：
	    - AWSへの再ログイン、ログの再取得、シークレットウィンドウでのアクセス、Cognitoの設定ファイルの確認
	    - `terraform state list` によるリソース一覧の取得と公式ドキュメントの内容の確認
	    - AWS公式料金表の確認及び費用の計算

  - 実装
    - AIツールを使った箇所：
      - 変更対象のファイル・コードの特定、実行コマンドの提示、ビルドによるファイル名やHTMLの参照先の変更、Planの差分の意味についての解説を求めた
    - 自分で確かめたこと：
      - ソースコードの編集、ビルド、Planの確認、apply及び元の構成への復元
      - 各工程で公開中の画面をリロードして変更の有無を確認したほか、ビルド前後のJavaScriptのファイル名やHTMLの参照先を確認した。
      - 再デプロイ後のチャット機能の動作確認や、復元後にTerraform及びGit上で差分がないことの確認も自分で行った。
  
  - 発展１
      - GitHub CopilotにPythonコード及びTerraformの設定の変更と、デプロイ前のテストを任せた。
      - 変更後のコードはGitHub Copilotの解説も参考に確認した。Secrets ManagerへのAPIキーの登録、planの差分確認、apply、チャット画面及びログによる動作確認は自分で行った。

- 気づき・疑問：
  - 基礎
    - Web画面がインターネットに公開されていることと、アプリの機能を誰でも利用できることは別であると理解した。また、画面に新規登録ボタンがないことだけでなく、Cognito側でも新規登録が制限されていることを設定ファイルから確認する必要があると分かった。
    - リソース一覧を確認したところ、一つの役割に対して複数のリソースが対応していることが分かった。例えば、APIの入口という一つの機能についても、リクエストの受付、認証、処理先への接続などを複数のリソースが分担しており、それらが連携することで一連の動作が実現されていることを理解した。
    - 職場の利用状況を参考に推論費用を試算したところ、短い質問・回答のチャット利用の場合と、エージェントなどの利用を想定して入出力のトークン数が増えた場合とで利用料金の振れ幅が非常に大きいことが分かった。業務用のAIサービスの費用を見積もる際には、利用者数や質問回数だけでなく、実際の利用形態を把握し、それに応じたトークン消費量を見積もることや、用途に適したモデルを選択することが重要だと感じた。
  - 実装
    - ソースコードの変更後、ビルド後、apply後のそれぞれの段階で公開中の画面を確認したことで、ソースコードの変更、ビルド、デプロイがそれぞれ別の工程であり、applyを実行するまでは公開中のアプリに変更が反映されないことを実感できた。
    - 今回変更したのはタイトルを記述した1行だけだったが、ビルドによってJavaScriptのファイル名が変わり、直接編集していないHTMLファイルの参照先も自動的に更新された。一部のコードの変更でも、関連するファイルに変更が波及することが分かった。
    - 一部のコードを変更した場合でも、Terraform上では既存リソースの更新として扱われるものと、新規作成・削除として扱われるものがあることが分かった。Planを確認する際には、単に作成・更新・削除の件数を見るだけでなく、どのリソースがどのような方法で変更されるのか、その変更が意図したものかを慎重に確認する必要があると感じた。
  - 発展１
    - LLMの接続先を変更するだけでも、APIの仕様の違いに対応するためのコードの修正に加え、認証情報の管理方法やIAMの権限設定の変更が必要になることが分かった。
    - また、AIにコードの修正を任せる場合でも、実行するコマンドの意味や影響を理解し、変更内容の妥当性を人間が判断する必要があると感じた。特に、Terraformのplanを読むことで、コードの変更が実際のAWSリソースにどのような影響を与えるのかを確認できる点が有用だと感じた。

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

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済 / 後で行う（予定の時期：　　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
