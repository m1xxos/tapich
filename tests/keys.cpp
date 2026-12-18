#include "../firmware/Tapich/Keys.h"
#include <cassert>
int main() {
  Keys k;
  for (unsigned i=0;i<20;i++) assert(!k.update(i%2,i));
  assert(!k.update(1,40));
  assert(!k.update(0,51));
  assert(k.update(0,71)==Keys::Previous);
  k.update(2,80); k.update(2,110);
  assert(k.update(2,180)==Keys::Next);
  assert(!k.update(2,900));
  k.update(0,910); assert(!k.update(0,930));
  k.update(1,940); k.update(1,960);
  k.update(3,970); k.update(3,990);
  assert(!k.update(3,5989));
  assert(k.update(3,5990)==Keys::Forget);
  assert(!k.update(3,6100));
  k.update(2,6200); assert(!k.update(2,6250));
  k.update(0,6300); assert(!k.update(0,6400));
}
