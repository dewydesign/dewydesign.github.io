// android/ 와 ios/ 를 만든 뒤 한 번 실행: 세로 화면 고정, 아이폰 암호화 질문 미리 답하기
import fs from 'node:fs';
const a='android/app/src/main/AndroidManifest.xml';
if(fs.existsSync(a)){let s=fs.readFileSync(a,'utf8');if(!s.includes('screenOrientation'))s=s.replace(/<activity\b/,'<activity\n            android:screenOrientation="portrait"');if(!s.includes('android.permission.VIBRATE'))s=s.replace('</manifest>','    <uses-permission android:name="android.permission.VIBRATE" />\n</manifest>');fs.writeFileSync(a,s);console.log('android 설정 완료')}
const p='ios/App/App/Info.plist';
if(fs.existsSync(p)){let s=fs.readFileSync(p,'utf8');s=s.replace(/(<key>UISupportedInterfaceOrientations(?:~ipad)?<\/key>\s*<array>)[\s\S]*?(<\/array>)/g,'$1\n\t\t<string>UIInterfaceOrientationPortrait</string>\n\t$2');
  if(!s.includes('ITSAppUsesNonExemptEncryption'))s=s.replace(/<\/dict>\s*<\/plist>/,'\t<key>ITSAppUsesNonExemptEncryption</key>\n\t<false/>\n\t<key>UIRequiresFullScreen</key>\n\t<true/>\n</dict>\n</plist>');fs.writeFileSync(p,s);console.log('ios 설정 완료')}
