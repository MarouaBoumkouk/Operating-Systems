#include "kernel/types.h"
#include "user/user.h"

int
main(void)
{
  // Make some activity for the report
  for(int i = 0; i < 5; i++){
    getpid();
  }
  pause(20);

  printf("\nSystem Call Report\n");
  printf("------------------\n");
  printf("getpid:\n");
  printf("  count = %d\n", getcount(11));
  printf("  time  = %ld ticks\n", gettime(11));
  printf("\npause:\n");
  printf("  count = %d\n", getcount(13));
  printf("  time  = %ld ticks\n", gettime(13));
  printf("\n");

  exit(0);
}
