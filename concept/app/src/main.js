// 앱의 시작점. 휴대폰 기능(안전한 저장, 진동, 공유, 뒤로 가기)을 잇고 나서 게임을 켠다
import {Capacitor} from '@capacitor/core';
import {App} from '@capacitor/app';
import {Haptics} from '@capacitor/haptics';
import {Preferences} from '@capacitor/preferences';
import {Share} from '@capacitor/share';

if(Capacitor.isNativePlatform()){
  // 휴대폰이 저장 공간을 비우면 localStorage 는 지워질 수 있다. 원본은 Preferences 에 두고 켤 때 되살린다
  try{
    const {keys}=await Preferences.keys();
    for(const key of keys){if(!key.startsWith('turtle.'))continue;const {value}=await Preferences.get({key});if(value!=null)localStorage.setItem(key,value)}
  }catch(e){console.warn('restore failed',e)}
  window.NATIVE={
    save:(key,value)=>Preferences.set({key,value}).catch(()=>{}),
    wipe:async()=>{const {keys}=await Preferences.keys();for(const key of keys)if(key.startsWith('turtle.'))await Preferences.remove({key})},
    buzz:ms=>Haptics.vibrate({duration:ms}).catch(()=>{}),
    share:text=>Share.share({text})
  };
  App.addListener('backButton',()=>{if(!window.onBack?.())App.exitApp()});
}else if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
await import('./game.js');
