/* Bir iyi programının açılışta Microsoft'un C çalışma ortamından istediği az şey: giriş
   noktası, iş parçacığına özel bellek dizini ve yığın yoklaması. Böylece exe Visual C++
   olmadan bağlanır, ek DLL istemez. build.sh kullanır. */
typedef unsigned long long u64;
typedef unsigned int u32;

__declspec(dllimport) void ExitProcess(u32 code);
int main(int argc, char **argv);

int _fltused = 0x9875;
u32 _tls_index = 0;

#pragma section(".tls", read, write)
#pragma section(".tls$ZZZ", read, write)
__declspec(allocate(".tls")) char _tls_start = 0;
__declspec(allocate(".tls$ZZZ")) char _tls_end = 0;

typedef struct { void *start, *end; u32 *index; void *callbacks; u32 zero, flags; } TlsDirectory;
const TlsDirectory _tls_used = {&_tls_start, &_tls_end, &_tls_index, 0, 0, 0};

/* C++ tür tanımlayıcısının gösterdiği tablo. iyi'nin hataları C++ istisnası olarak fırlatılır;
   yakalarken yalnız tanımlayıcı adları karşılaştırılır, bu tablo hiç çağrılmaz. */
const void *const type_info_table[2] __asm__("??_7type_info@@6B@") = {0, 0};

__asm__(
    ".globl __chkstk\n"
    "__chkstk:\n"
    "  pushq %rcx\n"
    "  pushq %rax\n"
    "  cmpq $0x1000, %rax\n"
    "  leaq 24(%rsp), %rcx\n"
    "  jb 2f\n"
    "1:\n"
    "  subq $0x1000, %rcx\n"
    "  testq %rcx, (%rcx)\n"
    "  subq $0x1000, %rax\n"
    "  cmpq $0x1000, %rax\n"
    "  ja 1b\n"
    "2:\n"
    "  subq %rax, %rcx\n"
    "  testq %rcx, (%rcx)\n"
    "  popq %rax\n"
    "  popq %rcx\n"
    "  retq\n");

void mainCRTStartup(void) {
  static char name[] = "iyiPing";
  char *argv[2] = {name, 0};
  ExitProcess((u32)main(1, argv));
}
