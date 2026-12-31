/* GitHub'daki son sürümün etiketi. Ayrı bir iş parçacığında sorulur: pencereyi bekletmez,
   program kapanırken beklenmez. Hiçbir şey indirmez; yalnız releases/latest adresinin
   yönlendirdiği yere bakar (".../releases/tag/v1.4.3"). Yanıt yoksa etiket boş kalır. */
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long long u64;
#define API __declspec(dllimport)

API void *CreateThread(void *, u64, u32 (*)(void *), void *, u32, u32 *);
API int CloseHandle(void *);
API void *WinHttpOpen(const u16 *, u32, const u16 *, const u16 *, u32);
API int WinHttpSetTimeouts(void *, int, int, int, int);
API void *WinHttpConnect(void *, const u16 *, u16, u32);
API void *WinHttpOpenRequest(void *, const u16 *, const u16 *, const u16 *, const u16 *, const u16 **, u32);
API int WinHttpSetOption(void *, u32, void *, u32);
API int WinHttpSendRequest(void *, const u16 *, u32, void *, u32, u32, u64);
API int WinHttpReceiveResponse(void *, void *);
API int WinHttpQueryHeaders(void *, u32, const u16 *, void *, u32 *, u32 *);
API int WinHttpCloseHandle(void *);

/* Denemede yerel bir sunucuya bakılabilsin diye. */
#ifndef HOST
#define HOST L"github.com"
#define PORT 443
#define FLAGS 0x800000 /* WINHTTP_FLAG_SECURE */
#endif

static u16 where[512];
static char tag[32];
static volatile int ready;

static void read_tag(void *request) {
  u32 size = sizeof where - 2, never = 0, i, n = 0, from = 0;
  WinHttpSetOption(request, 88, &never, 4); /* yönlendirme izlenmez */
  if (!WinHttpSendRequest(request, 0, 0, 0, 0, 0, 0) || !WinHttpReceiveResponse(request, 0)) return;
  if (!WinHttpQueryHeaders(request, 33, 0, where, &size, 0)) return; /* Location */
  for (i = 0; where[i]; i++)
    if (where[i] == '/') from = i + 1;
  if (from < 4 || where[from - 2] != 'g' || where[from - 3] != 'a' || where[from - 4] != 't') return;
  for (i = from; where[i] && where[i] < 128 && n < sizeof tag - 1; i++) tag[n++] = (char)where[i];
}

static u32 look(void *unused) {
  /* 4: Windows'un vekil sunucu ayarları */
  void *session = WinHttpOpen(L"iyiPing", 4, 0, 0, 0), *host = 0, *request = 0;
  (void)unused;
  if (session) {
    WinHttpSetTimeouts(session, 10000, 10000, 10000, 10000);
    host = WinHttpConnect(session, HOST, PORT, 0);
  }
  if (host) request = WinHttpOpenRequest(host, L"HEAD", L"/ahmtozdmr/iyiPing/releases/latest", 0, 0, 0, FLAGS);
  if (request) {
    read_tag(request);
    WinHttpCloseHandle(request);
  }
  if (host) WinHttpCloseHandle(host);
  if (session) WinHttpCloseHandle(session);
  ready = 1;
  return 0;
}

void update_start(void) {
  void *thread = CreateThread(0, 0, look, 0, 0, 0);
  if (thread) CloseHandle(thread);
}

/* Yanıt gelene dek 0. */
const char *update_tag(void) { return ready ? tag : 0; }
