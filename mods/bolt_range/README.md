# bolt_range

Vehicle and turret bolts reach 400 m, matching the port's 400 m bot vehicle targeting range. Before, they expired after 56–300 m and vanished mid-air.

The patch changes 12 guns, including the AT-TE, AT-ST, AT-AT, AAT, Republic hover tank, chain/infantry turrets and Hoth laser turret. It only raises `bulletExpireTime`, taking inherited speeds from `templates/weapons_bf.res` into account. Infantry guns (`default_*`) are left as they are.

Build it in a scratch copy of the compiler work folder. Never build in `DATA\`.
```
python -I patch_res.py <work>\data\bf\templates\weapons_bf.res <wii guninfomgr.res> <work>\data\bf\mgrsetup\guninfomgr.res
FrdEmbeddedResCompiler.exe -I . -o out -l <DATA>\files\assets\bf\embed_wi_v4\data\bf\templates.war data/bf/mgrsetup/guninfomgr.res
```
To install, copy `out\data\bf\mgrsetup\guninfomgr.war` to `<Game>\Addon\assets\bf\embed_wi_v4\data\bf\mgrsetup\`. Delete that file to uninstall.

Verified so far: the decompiled diff against the shipped file contains only `bulletExpireTime` lines.

Still to check in game:
- The startup log should still show `[xrveh] …guninfomgr.war: … added`, meaning the port's vehicle patch accepts the file.
- Bolts should reach their targets.
