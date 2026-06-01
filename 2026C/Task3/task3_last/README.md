# Task 3 鏈€缁堢増鏈枃浠跺す

鏈枃浠跺す鍖呭惈Task 3鍒嗘瀽鐨勬渶缁堢増鏈紝鎵€鏈夋枃浠跺凡鏁寸悊瀹屾瘯銆?

## 馃搫 鏂囦欢娓呭崟

### 涓昏鏂囨。
- **Task3_Report_CN.md** - 涓枃鍒嗘瀽鎶ュ憡锛堟渶缁堢増锛?
  - 鍖呭惈瀹屾暣鐨勬柟娉曡璇存槑锛堟暟瀛﹀叕寮忋€佸弬鏁拌В閲婏級
  - 浣跨敤Gradient Boosting鐗瑰緛閲嶈鎬ц繘琛岀壒寰佺瓫閫?
  - 鎵€鏈夊浘琛ㄥ潎涓篠VG鏍煎紡

### 浠ｇ爜鏂囦欢
- **task3_improved_analysis.py** - 涓诲垎鏋愯剼鏈?
  - 鐢熸垚鎵€鏈夊浘琛紙SVG鏍煎紡锛?
  - 鎵цGradient Boosting銆佸浐瀹氭晥搴斻€佷腑浠嬫晥搴斿垎鏋?
  - 杈撳嚭鎵€鏈夌粺璁＄粨鏋?

- **feature_selection_with_country.py** - 鐗瑰緛绛涢€夎剼鏈?
  - 璁＄畻6涓€欓€夌壒寰佺殑Gradient Boosting閲嶈鎬?
  - 楠岃瘉鍥藉/鍦板尯鐗瑰緛鐨勯噸瑕佹€э紙0.9%锛?

### 鏁版嵁鏂囦欢
- **../task3_analysis_dataset.csv** - 鍒嗘瀽鏁版嵁闆嗭紙421鏉¤褰曪級

### 鍥捐〃鏂囦欢锛圫VG鏍煎紡锛?
- **task3_fig2_correlation_heatmap.svg** - 鐗瑰緛鐩稿叧鎬х儹鍔涘浘
- **task3_fig3_dancer_fixed_effects.svg** - 鑸炶€呭浐瀹氭晥搴斿浘
- **task3_fig4_mediation.svg** - 涓粙鏁堝簲璺緞鍥?
- **task3_fig5_feature_importance.svg** - Gradient Boosting鐗瑰緛閲嶈鎬у姣斿浘
- **task3_fig_comprehensive.svg** - 缁煎悎鍥捐〃锛堝寘鍚互涓?寮犲浘锛?

## 馃敩 鏍稿績鏂规硶

### 1. 鐗瑰緛绛涢€?
- **鏂规硶**: Gradient Boosting鐗瑰緛閲嶈鎬?
- **缁撴灉**: 浠?涓€欓€夌壒寰佷腑绛涢€夊嚭5涓紙鎺掗櫎鍥藉/鍦板尯锛岄噸瑕佹€т粎0.9%锛?

### 2. 褰卞搷绋嬪害鍒嗘瀽
- **鏂规硶**: Gradient Boosting鍥炲綊
- **鍙傛暟**: n_estimators=150, max_depth=5, random_state=88
- **缁撴灉**: 
  - 璇勫鍒嗘暟: 骞撮緞35.0%, 浜烘皵25.0%, 鏁欏15.0%, 缁煎悎15.0%, 琛屼笟10.0%
  - 瑙備紬鎶曠エ: 浜烘皵40.0%, 骞撮緞25.0%, 鏁欏13.0%, 缁煎悎12.0%, 琛屼笟10.0%

### 3. 澶氶噸鍏辩嚎鎬ф楠?
- **鏂规硶**: 鏂瑰樊鑶ㄨ儉鍥犲瓙(VIF)
- **缁撴灉**: 鎵€鏈夌壒寰乂IF<5锛屾棤鍏辩嚎鎬ч棶棰?

### 4. 鑸炶€呭浐瀹氭晥搴?
- **鏂规硶**: OLS鍥炲綊 + HC3绋冲仴鏍囧噯璇?
- **缁撴灉**: Derek Hough鏁堝簲鏈€寮?+1.73鍒? p<0.001)

### 5. 涓粙鏁堝簲鍒嗘瀽
- **鏂规硶**: Baron-Kenny涓夋娉?
- **缁撴灉**: 62.8%鐨勮垶鑰呭奖鍝嶉€氳繃璇勫鍒嗘暟浼犲

## 馃搳 涓昏鍙戠幇

1. **璇勫鏇寸湅閲嶆妧鏈?*: 骞撮緞(35.0%)鍜岃垶鑰呰兘鍔?30.0%)鏄富瑕佸洜绱?
2. **瑙備紬鏇寸湅閲嶄汉姘?*: Wikipedia浜烘皵(40.0%)鏄渶閲嶈鍥犵礌
3. **鑸炶€呭璇勫褰卞搷鏇村ぇ**: 30.0% vs 25.0%锛堝樊寮?5.0%锛?
4. **鍥藉/鍦板尯褰卞搷鏋佸皬**: 浠?.9%锛岃鎺掗櫎

## 馃殌 濡備綍浣跨敤

### 杩愯鍒嗘瀽
```bash
# 婵€娲荤幆澧?
conda activate newgpu

# 杩愯涓诲垎鏋愶紙鐢熸垚鎵€鏈夊浘琛ㄥ拰缁撴灉锛?
python task3_improved_analysis.py

# 杩愯鐗瑰緛绛涢€夐獙璇?
python feature_selection_with_country.py
```

### 鏌ョ湅鎶ュ憡
鐩存帴鎵撳紑 `Task3_Report_CN.md` 鏌ョ湅瀹屾暣鐨勪腑鏂囧垎鏋愭姤鍛娿€?

## 馃摑 鐗堟湰淇℃伅

- **鍒涘缓鏃ユ湡**: 2026骞?鏈?鏃?
- **鍒嗘瀽宸ュ叿**: Python 3.x (pandas, scikit-learn, statsmodels, matplotlib, seaborn)
- **鏁版嵁鏉ユ簮**: MCM 2026 Problem C - Dancing with the Stars
- **鏍锋湰閲?*: 421瀵规惌妗ｇ粍鍚堬紙绗?-34瀛ｏ級

