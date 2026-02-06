<html>
<head>
<title>컨텐츠 등록하기</title>
<meta http-equiv="content-type" content="text/html; charset=euc-kr" />
<link href="//fs.filejo.com/up/main/css/filejo.css" rel="StyleSheet" type="text/css">
<link rel="icon" type="image/png" sizes="32x32" href="//wimg.filejo.com/index/favicon_b.ico">
<style type="text/css">
	body,div,ul,li{border: 0; padding: 0; margin: 0;}
    ul, li {list-style: none;}
	td{font-family:굴림;font-size:9pt;}
	.input_text{font-family:굴림;font-size:9pt;color:#333333;height:19;border:1 solid #cccccc;padding-top:2}
	.select_text{background-color:#f5f5f5;height:18;font-size:9pt;font-family:굴림;color:#333333}
</style>

<script type="text/javascript" src="../js/basic.php"></script>

<script type='text/javascript' src='/cheditor/cheditor.js'></script>

<script type="text/javascript" src="../js/httpRequest.js"></script>
<script type="text/javascript" src="../js/ban.php"></script>
<script type="text/javascript" src="../js/upload.php"></script>

<script type="text/javascript" src="https://www.filejo.com/main/js/launchers.js"></script>

    <script language="javascript" src="/mmsv/mmsv64.js"></script>

<script language="Javascript">
function openAddItem() {
	openWin('../popup/add_item.php','add_item','440','320','no');
}
function searchCopyRight() {
	openWin('../popup/search_copyright.php','search_copyright','607','505','yes');
}
function uploadFile() {
	openWin('insert_file.php','insert_file','730','500','no');
}

function cb_chk_succ(data){
    // console.log('Launcher SUCCESS');
}
function cb_chk_fail(data){
    // console.log('Launcher FAIL');
    document.getElementById('launcherInstallLayer').style.display = 'block';
    document.body.style.overflow = 'hidden';
}
launch_check(cb_chk_succ, cb_chk_fail);

function joAppDown() {
    document.getElementById('launcherInstallLayer').style.display = 'none';
    document.body.style.overflow = 'auto';

    location.href = "https://wimg.filejo.com/mmsv/FileJo_setup.exe?st=N-hJmgluOfRuu-RV-nq1Lw&e=1763957170";
}

</script>
</head>
<body onload="winResize()">

<div class="detail_laybox_area" id="launcherInstallLayer">
    <ul class="detail_laybox">
        <ul class="detail_top_area">
            <a href="#" onClick="document.getElementById('launcherInstallLayer').style.display = 'none';document.body.style.overflow = 'auto';return false;"><li class="detail_closebtn"></li></a>
            <li class="detail_underline"></li>
        </ul>
        <ul class="detail_img_area">
            <li class="detail_img001"></li>
        </ul>
        <ul class="detail_img_area">
            <li class="detail_img002"></li>
            <a href="#" onClick="joAppDown();return false;"><li class="detail_img005"></li></a>
            <a href="#" onClick="joAppDown();return false;"><li class="detail_img006"></li></a>
        </ul>
    </ul>
</div>

<table width="820" border="0" cellspacing="0" cellpadding="0">
<form name="frm" method="POST" action="/main/module/uploadPrc.php" onsubmit="return uploadFrmCheckNew('Y');">
<input type="hidden" name="act" value="ok">
<input type="hidden" name="size" value="">
<input type="hidden" name="user_id" value="dhong3737">
<input type="hidden" name="link_idx" value="">
<input type="hidden" name="code_title" value="">
<input type="hidden" name="option_title" value="">
<input type="hidden" name="filename" value="">
<input type="hidden" name="filetype" value="">
<input type="hidden" name="mmsv_files" value="">
<input type="hidden" name="uploader" value="">
<input type="hidden" name="passMP3" value="N">
<input type="hidden" name="agreeEncode" value="">
<textarea name="addBr" style="display:none">&nbsp;&nbsp;</textarea>
    <tr>
        <td>
            <table width="100%" border="0" cellspacing="0" cellpadding="0">
	            <tr>
		            <td background="//wimg.filejo.com/popup/top_title_bg.gif" height="34" style="padding-left:15px" class="w_b">
		                <img src="//wimg.filejo.com/icon/arrow_white.gif" width="3" height="3" align="absmiddle">등록하기
                    </td>
	            </tr>
                <tr>
                    <td align="center">
                        <table width="100%" border="0" cellspacing="0" cellpadding="0">
                            <tr>
                                <td bgcolor="294163" width="2"></td>
                                <td align="center">
                                    <table width="100" border="0" cellspacing="0" cellpadding="3">
                                        <tr>
                                            <td height="7"></td>
                                        </tr>
                                    </table>
                                    <table width="790" border="0" cellspacing="0" cellpadding="0">
                                        <tr>
                                            <td bgcolor="dde0f4" height="1"></td>
                                        </tr>
                                        <tr>
                                            <td bgcolor="ffffff" height="1"></td>
                                        </tr>
                                        <tr>
                                            <td>
                                                <table width="790" border="0" cellspacing="0" cellpadding="0">
                                                    <tr>
                                                        <td height="25" align="center" bgcolor="f8f8fd">
                                                            <table width="98%" border="0" cellspacing="0" cellpadding="0">
                                                                <tr>
                                                                    <td class="a_b" width="80">
                                                                        <img src="//wimg.filejo.com/icon/dot_icon.gif" width="3" height="3" align="absmiddle">&nbsp;제<img src="//wimg.filejo.com/icon/1-1.gif" width="30" height="5" align="absmiddle">목 :
                                                                    </td>
                                                                    <td>
                                                                        <input type="text" name="title" id="disp_title" value="" style="font-size:9pt ; color:#000000 ; background-color:#f5f5f5 ; border:1 solid #cccccc ; width:98% ; height:17px"  maxlength="50" onmousedown="this.style.backgroundImage='url(none)';">
                                                                    </td>
                                                                    <td width="85">
                                                                        <img src="//wimg.filejo.com/icon/up/but_copyright.gif" width="75" height="18" border='0' style='cursor:pointer;' onclick='searchCopyRight()'>
                                                                    </td>
                                                                    <td width="75">
                                                                        <img src="//wimg.filejo.com/icon/up/apply_item.gif" width="75" height="18" border='0' style="cursor:pointer;" onclick="openAddItem()">
                                                                    </td>
                                                                </tr>
                                                                <script>bgControl(document.getElementById('disp_title'),'//wimg.filejo.com/icon/up/up_inputbg1.gif');</script>
                                                            </table>
                                                        </td>
                                                    </tr>
                                                    <tr>
                                                        <td background="//wimg.filejo.com/icon/w_point.gif" height="1"></td>
                                                    </tr>
                                                    <tr>
                                                        <td height="25" align="center" bgcolor="f8f8fd">
                                                            <table width="98%" border="0" cellspacing="0" cellpadding="0">
                                                                <tr>
                                                                    <td width="80" class="a_b">
                                                                        <img src="//wimg.filejo.com/icon/dot_icon.gif" width="3" height="3" align="absmiddle">&nbsp;파일/폴더:
                                                                    </td>
                                                                    <td>
                                                                        <input type="text" name="filepath" id="disp_filepath" value="" style="font-size:9pt ; color:#000000 ; background-color:#f5f5f5 ; border:1 solid #cccccc ; width:98% ; height:17px" maxlength="99" readonly=readonly onmousedown="this.style.backgroundImage='url(none)';">
                                                                    </td>
                                                                    <td width="85">
                                                                        

                                                                                                                                                <img src="//wimg.filejo.com/icon/up/bt_file_reg.gif" width="71" height="21" style="cursor:pointer;" onclick="launch_dir('1', cb_file_succ, cb_file_fail, {type:'file'}, cb_files_json);">
                                                                        
                                                                                                                                            </td>
					                                                <td width="75">
                                                                        
                                                                                                                                                <img src="//wimg.filejo.com/icon/up/bt_folder_reg.gif" width="71" height="21" style="cursor:pointer;" onclick="launch_dir('2', cb_file_succ, cb_file_fail, {type:'folder'}, cb_files_json);">
                                                                        
                                                                                                                                        <script>bgControl(document.getElementById('disp_filepath'),'//wimg.filejo.com/icon/up/up_inputbg_02.gif');</script>
                                                            </table>
                                                        </td>
                                                    </tr>
                                                    <tr>
                                                        <td background="//wimg.filejo.com/icon/w_point.gif" height="1"></td>
                                                    </tr>
                                                    <tr>
                                                        <td height="25" align="center" bgcolor="f8f8fd">
                                                            <table width="98%" border="0" cellspacing="0" cellpadding="0">
                                                                <tr>
                                                                    <td width="80" class="a_b">
                                                                        <img src="//wimg.filejo.com/icon/dot_icon.gif" width="3" height="3" align="absmiddle">&nbsp;분<img src="//wimg.filejo.com/icon/1-1.gif" width="30" height="5" align="absmiddle">류 :
                                                                    </td>
                                                                    <td width="195">
                                                                        <select name="code_cate" class="select_text" onchange="makeCodeSel(this.options[selectedIndex].value , '')">
                                                                            <option value="">분류</option>
                                                                            <option value="MOV"  >영화</option><option value="DRA"  >드라마</option><option value="MED"  >동영상</option><option value="GME"  >게임</option><option value="ANI"  >애니</option><option value="UTL"  >유틸</option><option value="DOC"  >문서</option><option value="EDU"  >교육</option><option value="ADT"  >성인</option><option value="PTB"  >휴대기기</option><option value="ETC"  >기타</option><option value="CTN"  >만화</option>                                                                        </select>&nbsp;
                                                                        <script>setSelect('code_cate','');</script>
                                                                        <select name="code" id="code" class="select_text" onchange="document.frm.code_title.value=this.options[selectedIndex].text;">
                                                                                                                                                    <option value="">소분류</option>
                                                                                                                                                </select>
                                                                    </td>
                                                                    <td>
                                                                        <input type="checkbox" name="flag_adult" id="flag_adult" value="1" onfocus="blur();" style="cursor:hand; vertical-align:middle;" onclick='javascript:adultbanner();'> <img src="//wimg.filejo.com/icon/icon_19.gif" border="0" style="vertical-align:middle;" align="absmiddle"> <label for="flag_adult" onfocus="blur();" style="cursor:hand; vertical-align:middle;" >성인자료</label>
                                                                    </td>
                                                                    <td width="76" class="a_b">
                                                                        <img src="//wimg.filejo.com/icon/dot_icon.gif" width="3" height="3" align="absmiddle"><b>파일용량 :</b>
                                                                    </td>
                                                                    <td align="center" id="printSize" width="60">0.0B</td>
                                                                </tr>
					                                            <input type="hidden" name="mEncoding" value="Y" >
					                                            <input type="hidden" name="cash" value="" >
					                                            <input type="hidden" name="main_where" value="0" >
                                                            </table>
                                                        </td>
                                                    </tr>
				                                    <tr>
                                                        <td bgcolor="ffffff" height="1" align="center"></td>
                                                    </tr>
				                                    <tr>
                                                        <td bgcolor="dde0f4" height="1" align="center"></td>
                                                    </tr>
                                                    <tr>
                                                        <td height="18" valign="middle"><font color="#FF0000"><b>* 불법 촬영물을 웹하드(포털)에서 업&다운 받는것은 범죄행위로 관련법률에 근거하여 처벌 받을 수 있습니다.</b></font></td>
                                                    </tr>
                                                    <tr>
                                                        <td height="18" valign="top"><font color="#FF0000"><b>* 성인 컨텐츠의 19금 성인자료 체크를 하지 않고 업로드 할 경우 컨텐츠 제재 및 판매자 자격이 정지 됩니다!</b></font></td>
                                                    </tr>
                                                    <tr>
                                                        <td height="18" valign="top"><font color="#FF0000"><b>* 스크린샷이 3장 이하 일 경우 LIVE 영상캡쳐로 임의 대체 됩니다.</b></font></td>
                                                    </tr>
                                                    <tr>
                                                        <td height="18" valign="top"><font color="#FF0000"><b>* 모바일 서비스를 위한 해당 컨텐츠 인코딩에 동의<span id='encodeAgree2' style='display:none;'>하지 않습니다.</span><span id='encodeAgree1' >합니다.</span></b></font></td>
                                                    </tr>
                                                </table>
                                            </td>
                                        </tr>
                                        <tr>
                                            <td bgcolor="e0d9d3" height="1"></td>
                                        </tr>
                                    </table>
                                    <table width="100" border="0" cellspacing="0" cellpadding="3">
                                        <tr>
                                            <td height="3"></td>
                                        </tr>
                                    </table>

                                    <TABLE width="790" border=0 cellspacing=0 cellpadding=5>
                                        <TR height="375">
                                            <TD id="content_height"> <!-- 내용영역 -->
                                            <textarea name="contents" id="contents" style="display:none"></textarea>
                                            <script type="text/javascript">


                                            var myeditor = new cheditor();
                                            myeditor.config.editorHeight = '100%';
                                            myeditor.config.editorWidth = '100%';
                                            myeditor.inputForm = 'contents';
                                            myeditor.run();

                                            </script>
                                            </TD>
                                        </TR>
                                    </TABLE>

                                    <table width="686" border="0" align="center" cellpadding="0" cellspacing="0" style="display:none;">
                                        <!-- ### 업로드 파일 추가를 위한 Form -->
                                        <tr valign="top">
                                            <td width="586">
                                                <select name="mmsv_upload_list" size="6" style="width:580; background-color=#F5F5F5;font-size:8pt;font-family:돋움;border:0" multiple class="textarea">
                                                    <option value='#'>-------------------------------------- 첨부될 파일 목록 ----------------------------------------</option>
                                                </select>
                                            </td>
                                            <td width="100">
                                                <table width="95" border="0" align="right" cellpadding="0" cellspacing="0">
                                                    <tr>
                                                        <td height="23" valign="top">
                                                            <a href="javascript:void(0)" onClick="javascript:mmsv_UploadRemove(); return false;" class="none"><!--<img src="images/edit/file_del.gif" width="95" height="22">--></a>
                                                        </td>
                                                    </tr>
                                                    <tr>
                                                        <td height="23" valign="top">
                                                            <a href="javascript:void(0)" onClick="javascript:mmsv_UploadSelect('select'); return false;" class="none"><!--<img src="images/edit/file_select.gif" width="95" height="22">--></a>
                                                        </td>
                                                    </tr>
                                                    <tr>
                                                        <td height="23" valign="top">
                                                            <a href="javascript:void(0)" onClick="javascript:mmsv_UploadSelect('unselect'); return false;" class="none"><!--<img src="images/edit/file_select_02.gif" width="95" height="22">--></a>
                                                        </td>
                                                    </tr>
                                                </table>
                                            </td>
                                        </tr>
                                    </table>

                                    <TABLE width="790" border=0 cellspacing=0 cellpadding=0>
                                        <TR><TD colspan="3" height="5"></TD></TR>
			                            <TR><TD bgcolor="ffffff" colspan="3" align="center"><img src=' //wimg.filejo.com/popup/19adult_2.gif' border='0' id='adultBanner' style='display:none'></TD></TR>
                                        <!--
                                        <TR><TD colspan="3" height="15"></TD></TR>
                                        <TR height="20" bgcolor="#f8f8fd">
                                            <TD  height="20">* 첨부된 이미지를 클릭하시면 이미지 사이즈를 조절 하실 수 있습니다.</TD>
                                            <TD width="70">내용칸크기 </TD>
                                            <TD width="45">
                                                <img src='//wimg.filejo.com/icon/up/down.gif' border='0' align="center" onclick="controlTable('d')" style="cursor:hand">
                                                <img src='//wimg.filejo.com/icon/up/up.gif' border='0'align="center" onclick="controlTable('u')" style="cursor:hand">
                                            </TD>
                                        </TR>
                                        <TR><TD colspan="3" height="1" bgcolor="ffffff"></TD></TR>
                                        <TR><TD colspan="3" height="1" bgcolor="dde0f4"></TD></TR>
                                        -->
                                    </TABLE>
                                    <TABLE width="100%" border=0 cellspacing=0 cellpadding=0>
				                        <TR height="35" valign="bottom">
				                            <TD align="center" id='uploadBtn'>
					                            <input type="image" src='//wimg.filejo.com/icon/up/bt_submit.gif' border='0'>&nbsp; &nbsp;
					                            <img src='//wimg.filejo.com/icon/up/bt_cancle.gif' border='0' onclick="window.self.close()">
				                            </TD>
				                        </TR>
                                    </TABLE>
                                    <table width="100" border="0" cellspacing="0" cellpadding="3">
                                        <tr>
                                            <td height="10"></td>
                                        </tr>
                                    </table>
                                </td>
                                <td bgcolor="294163" width="2"></td>
                            </tr>
                        </table>
                    </td>
                </tr>
                <tr>
                    <td align="center" bgcolor="294163" height="2"></td>
                </tr>
            </table>
        </td>
    </tr>
</form>
</table>
<div style="display:none;position:absolute;left:270;top:325;z-index:3; visibility: hidden" id='divUploadIng'>
    <TABLE width="100%" cellpadding="0" cellspacing="0" border="0">
        <TR>
            <TD><img src="//wimg.filejo.com/icon/uploading.gif" border="0"></TD>
        </TR>
    </TABLE>
</div>
</body>
</html>
<script>document.frm.cash.readOnly=true;</script><script>
	if(document.frm.main_where.checked==true){
		document.getElementById('adultBanner').style.display="";
	}else{
		document.getElementById('adultBanner').style.display="none";
	}

    window.resizeBy(0, window.screen.availHeight - window.outerHeight);
    window.focus();


        myeditor.config.editorHeight = window.screen.availHeight - 430;
    </script>