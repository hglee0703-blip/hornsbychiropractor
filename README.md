# Hornsby Chiropractor

Test website for GitHub and Cloudflare Pages deployment.

## Cloudflare Pages Settings

- Framework preset: None
- Build command: leave blank
- Build output directory: `/`

After the first deploy, Cloudflare will provide a temporary `*.pages.dev`
address. Use that address to review the site before changing the live domain's
DNS from Bluehost to Cloudflare.

## Automation

### Blog Post Every 3 Days
GitHub Actions가 매일 발행 시점을 확인하고, 마지막 글로부터 3일이 지난 날에 OpenAI로 자연스러운
블로그 글과 손그림 2D 애니메이션풍 삽화 2장을 만들어 자동 발행합니다.

- **`.github/workflows/daily-blog.yml`** — 매일 간격 확인 + 3일 간격 발행 + 수동 실행용 `workflow_dispatch`
- **`scripts/generate_blog.py`** — 전체 파이프라인 (주제 선정 → 글 생성 → 이미지 → 발행 → 텔레그램 알림)
  의존성은 `scripts/requirements.txt`에서 관리

[블로그 자동화 상세 안내](scripts/README.md)

### Google Business Profile Auto-Post
블로그 자동 발행 작업이 실제로 성공한 직후 Google Business Profile에 자동으로
지역 게시물(local post)을 등록합니다. GitHub 예약 실행이 늦어져도 실행 순서가 바뀌지 않습니다.

- **`.github/workflows/gbp-post.yml`** — 블로그 발행 성공 후 실행 + 수동 실행용 `workflow_dispatch`
- **`scripts/generate_gbp_post.py`** — OAuth2 refresh → GBP API v4 `localPosts.create` 호출
  의존성: `requests` (블로그와 동일)

[초기 설정 가이드 (OAuth 2.0 토큰 발급)](scripts/gbp_oauth_setup.md)

#### 설정 방법

1. `scripts/gbp_oauth_setup.md`의 **Step 1–3**을 따라 Google Cloud OAuth 클라이언트를
   생성하고, **한 번만** 브라우저에서 Google 계정에 동의하여 refresh token을 획득합니다.
2. 다음 GitHub Secrets을 저장소에 등록합니다:

| Secret | 값 |
|--------|-----|
| `GOOGLE_CLIENT_ID` | OAuth 2.0 클라이언트 ID |
| `GOOGLE_CLIENT_SECRET` | OAuth 2.0 클라이언트 비밀번호 |
| `GBP_REFRESH_TOKEN` | 한 번 발급받은 refresh token (수명: revoked까지) |
| `GBP_LOCATION_ID` | `accounts/{accountId}/locations/{locationId}` (Full resource name) |
| `GBP_ACCOUNT_ID` | 계정 ID (선택 — GBP_LOCATION_ID가 full resource name이면 불필요) |

3. 모든 OAuth Secret을 등록한 뒤 Actions의 **Variables** 탭에 `GBP_ENABLED=true`를
   추가하면 성공한 블로그 발행 뒤 GBP 자동 게시가 활성화됩니다.

> 💡 `TELEGRAM_BOT_TOKEN`과 `TELEGRAM_CHAT_ID`는 기존 블로그 워크플로에서 이미 설정되어 있습니다.

4. GitHub → **Actions** 탭에서 **GBP auto-post** 워크플로우를 수동 실행하면:
   - 블로그 글이 없으면 최신 블로그 글 제목+요약+링크로 자동 포스트 생성
   - `gbp-posts.json`에 결과 기록 (자동 커밋됨)
   - 실패 시 Telegram으로 알림

#### 수동 실행 (workflow_dispatch)
- **post_text**: 커스텀 요약 글자 (기본값: 자동 생성)
- **post_url**: CTA 버튼 URL (기본값: 최신 블로그 URL)
- **cta_type**: `LEARN_MORE` / `BOOK` / `ORDER` / `SHOP` / `SIGN_UP` / `CALL` (기본값: `LEARN_MORE`)
- **media_url**: 포스트 이미지 URL (선택, jpg/png, ≤5MB, ≥400×300)

CLI: `gh workflow run gbp-post.yml -f post_text="Weekly office hours every Tuesday"`

### IndexNow (Bing·ChatGPT 검색 색인 알림)
ChatGPT 검색과 Copilot은 Bing 등 외부 검색 색인을 바탕으로 답하므로, Bing이 아직 수집하지 않은
페이지는 인용될 수 없습니다. 페이지가 새로 생기거나 바뀌거나 삭제되면 배포가 끝난 뒤
IndexNow로 Bing(및 Naver, Yandex, Seznam, Yep)에 바로 알립니다.

- **`.github/workflows/indexnow.yml`** — `main`에 HTML 변경이 머지될 때, 블로그 자동 발행이 성공한
  뒤, 그리고 수동 실행(`workflow_dispatch`, 기본값 `all` = sitemap 전체 제출) 때 실행
- **`scripts/indexnow.py`** — 바뀐 페이지 URL 계산 → 실제 사이트에 반영될 때까지 대기 → 제출
- **`74d37107854b85468347ea8e9a8fc762.txt`** — 사이트 소유 확인용 공개 키 파일입니다.
  지우거나 이름을 바꾸지 마세요 (바꾸면 제출이 HTTP 403으로 거부됩니다).

키 파일이 처음 머지될 때는 sitemap의 모든 URL을 한 번 제출합니다. 추가 Secret은 필요 없습니다.
