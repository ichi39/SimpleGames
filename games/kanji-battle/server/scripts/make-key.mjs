// 管理用の鍵を作る。見分けにくい文字（0 O 1 I L）は使わない。約128ビット
import { randomInt } from 'node:crypto';
const A = '23456789ABCDEFGHJKMNPQRSTUVWXYZ';
const s = Array.from({ length: 26 }, () => A[randomInt(A.length)]).join('');
console.log(s.match(/.{1,5}/g).join('-'));
