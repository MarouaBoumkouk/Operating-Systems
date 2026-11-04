#include "kernel/types.h"
#include "user/user.h"

int main(void){

int before;
int after;

before = getcount(11);

for(int i =0; i < 10; i++){
    getpid();
}

after = getcount(11);

printf("getpid count before: %d\n", before);
printf("getpid count after: %d\n", after);
printf("diff :  %d\n", after - before);


exit(0);


}
