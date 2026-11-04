
#include "kernel/types.h"
#include "user/user.h"

int main(void){

int result1;
int result2;

result1 = getcount(0);
result2 = getcount(99);

printf("getcount(0) = %d\n", result1);
printf("getcount(99)= %d\n", result2);

exit(0);
}
