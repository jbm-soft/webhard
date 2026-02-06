
<html>
<head>
	<title>컨텐츠 등록하기</title>
	<meta http-equiv="content-type" content="text/html; charset=euc-kr" />
	<meta http-equiv="X-UA-Compatible" content="IE=edge">
	<style>
		body {background-color:#f5f5f5; }
		.banner_uptop  { height:60px; width:100%; margin-bottom:5px;background:url('//ximage.sharebox.co.kr/images/banner/banner_uptop_01.gif')  #34394f no-repeat;  background-position:center;}
	</style>
	<script language="javascript" src="/js/jquery-1.10.2.js"></script>
	<script language="javascript" src="/js/common.js.php"></script>
	<script type="text/javascript" src="/cscenter/editer/js/HuskyEZCreator.js"></script>
    <script type="text/javascript" src="/js/common/common.js?v_1.0"></script>
    <script type="text/javascript" src="/js/common/websock.js?ver=1763747270"></script>

	<link rel="stylesheet" href="/css/popup.css?var=1763747270">

	<script language="JavaScript">
        function code_cate_select() {
            var f = document.base_form;
            var list;
            var index1 = f.code_cate.selectedIndex;
            f.code.length = 0;
            f.code.length++;
            f.code[f.code.length-1].value = "";
            f.code[f.code.length-1].text = "소분류";

            if(f.code_cate[index1].value == "MVO") {
                jQuery('#span_new').show();
            } else {
                jQuery('#span_new').hide();
            }

            if(f.code_cate[index1].value == "ADT") {
                $('input[name=flag_adult]').prop("checked", true);
            } else {
                $('input[name=flag_adult]').prop("checked", false);
            }


            if(index1 == 0 || index1 == -1)
                return;

            eval("list = f.code_"+f.code_cate[index1].value);
            for(i = 0; i < list.length; i++) {
                f.code.length++;
                f.code[f.code.length-1].value = list[i].value;
                f.code[f.code.length-1].text = list[i].text;
            }

            if(f.code_cate[index1].value == "ADT") {
                $('#code option[value="ADT_001"]').prop('selected', 'selected');
            }

			if(f.code_cate[index1].value == "DOC") {
				$('#adultCheckBoxArea').hide();
				$('#adultCheckBoxImg').hide();
			}else{
				$('#adultCheckBoxArea').show();
				$('#adultCheckBoxImg').show();
			}
        }

		function code_sub_cate_select(obj){
			if($(obj).val()=="DOC_003" || $(obj).val()=="DOC_006"){
				$('input[name=flag_adult]').prop("checked", true);
			}
		}

        function item_tab_layer() {
            jQuery('#item_tab').show();
        }

        var chk_blod;
        function itemusebold() {
            if(0 <= 0) {
                alert('아이템이 부족합니다.');
                return 0;
            }

            if(chk_blod == 1) {
                alert('이미 볼드아이템이 적용되었습니다.');
                return 0;
            }

            var f = document.base_form;
            f.item_3.value ='bold';
            jQuery("#img_bold").attr('class','item_color2 on');
            chk_blod = 1;
        }

        function applyColor(color,obj) {
            if(0 <= 0) {
                alert('아이템이 부족합니다.');
                return 0;
            }

            var f = document.base_form;
            f.item_1.value =color
            jQuery("[id^='img_color']").attr('class','item_color');
            jQuery("#"+obj.id).attr('class','item_color2 on');
        }

        function agree_flag_multi_uploader_mypage() {
            var check_yn = $('#agree_flag_check');
            if(check_yn.is(":checked") == true) {
                check_yn.val('Y');
            } else {
                check_yn.val('N');
                alert("위 내용에 동의하셔야 해당 서비스를 이용하실 수 있습니다.");
                return;
            }

            var param = "todo=seller_flag_agree&check_yn="+check_yn.val();

            jQuery.ajax({
                type: "POST",
                url: "/storage/storage.php",
                async: true,
                data: param,
                success : function(data) {
                    if(data == "OK") {
                        $('.upseller_up').hide();
                        alert("등록 완료되었습니다.");
                        window.location.reload();
                    } else {
                        alert(data);
                    }
                }
            });
        }
    </script>
</head>
<body>

<form name="base_form" method="POST" action="?" onsubmit="return false;" target="execFrame">
	<input type="hidden" name="todo" value="upload_exec">
	<input type="hidden" name="size" value="">
	<input type="hidden" name="user_id" value="dhong3737">
	<input type="hidden" name="link_idx" value="0">
	<input type="hidden" name="code_title" value="">
	<input type="hidden" name="option_title" value="">
	<input type="hidden" name="filename" value="">
	<input type="hidden" name="filetype" value="">
	<input type="hidden" name="mmsv_files" id="mmsv_files" value="" style="width:100%;">
	<input type="hidden" name="hash_filename" value="">
	<input type="hidden" name="item_1" id="item_1" value="">
	<input type="hidden" name="item_3" id="item_3" value="">
    <input type="hidden" name="filepath" id="filepath" value=""style="width:100%;">


	<div class="pop_top">
		<li class="pop_name_b">판매자 업로드 하기</li>
		<li class="pop_rig_logo"></div>
	</div>

	<div class="popup_seller">
		<div class="popup_seller_s">
			<div class="banner_uptop"></div>
			<table width="100%" class="tb">
				<tr>
					<td class="td_line tit">제목</td>
					<td colspan="5" class="td_line"><input type="text" name="title" id="title" value="" class="seller_input" style="width:100%;" maxlength="99"></td>
					<td class="td_line alignL"><img src="//ximage.sharebox.co.kr/images/btn/but_copyright.gif" border="0" border="0" style="cursor:pointer;"  align="absmiddle" class="mar_rig5" onclick="window.open('https://sharebox.co.kr/cscenter/board.php?todo=list&todosub=copyright');return false"><!--<img src="//ximage.sharebox.co.kr/images/btn/apply_item.gif" border="0" style="cursor:hand" align="absmiddle" onClick="item_tab_layer();">!--></td>
				</tr>

				<!-- 아이템적용 S !-->
				<tr id="item_tab" style="display:;">
					<td class="td_line tit" >아이템 적용</td>
					<td colspan="3" class="td_line" >
						<div class="my_item2">
							<li>
								<img src="//ximage.sharebox.co.kr/images/icon/item_use_bold.gif" id="img_bold"  class="item_color2" onclick="itemusebold();" align="absmiddle">
								<div class="my_txt2 bold"> 볼드 아이템 </div>
								<div class="my_txt2">[수량 :0개]</div>
							</li>

							<li>
								<img src="//ximage.sharebox.co.kr/images/icon/item_use_color.gif" id="img_color_1"  class="item_color2"  onclick="applyColor('#ce505f',this);"  align="absmiddle">
								<div class="my_txt2 bold">색상사용[랜덤]</div>
								<div class="my_txt2"> [수량 :0개]</div>
							</li>
						</div>
					</td>

					<td class="td_line alignC" ><a href="/mypage/?todo=seller_item" target="_blank"><img src="//ximage.sharebox.co.kr/images/btn/but_itembuy.gif" class="mar_rig10"></a></td>
					<td class="td_line tit td_lineL"  >포인트</td>
					<td class="td_line alignL" style="width:100px;" ><input type="text" name="cash" value="" class="seller_input"  size="8" maxlength="6" readonly style="float:left;">
						<span style="float:left;padding-left:5px;">P</span>
                    </td>
				</tr>
                <!-- 아이템적용 E !-->
				
				<tr>
					<td class="td_line tit alignL">분류</td>
					<td class="td_line alignL" colspan="2" style="width:240px;">
						<select name="code_cate" id="code_cate" class="seller_select" onchange="code_cate_select();" style="width:100px;">
							<option value="">대분류</option>
							<option value="MVO" >영화</option>
							<option value="DRA" >드라마</option>
							<option value="MED" >동영상</option>
							<option value="ANI" >애니</option>
							<option value="DOC" >도서</option>
							<option value="ETC" >기타</option>
							<option value="ADT" >성인</option>
						</select>&nbsp;

						<select name="code" id="code" class="seller_select mar_rig5" style="width:100px;" onchange="code_sub_cate_select(this);">
							<option value="">소분류</option>
						</select>

						<select name="code_TOP" class="seller_select mar_rig5" style="display:none;float:left;" >
                                <option value="TOP_ALL" >전체</option>
                                <option value="TOP_MVO" >영화</option>
                                <option value="TOP_DRA" >드라마</option>
                                <option value="TOP_MED" >동영상</option>
                                <option value="TOP_ANI" >애니</option>
						</select>
						<select name="code_MVO" class="seller_select mar_rig5" style="display:none;float:left;" >
                                
                                <option value="MVO_002" >한국영화</option>
                                <option value="MVO_005" >코메디</option>
                                <option value="MVO_010" >드라마</option>
                                <option value="MVO_004" >SF판타지/액션</option>
                                <option value="MVO_008" >가족/유아</option>
                                <option value="MVO_003" >공포/스릴러</option>
                                <option value="MVO_007" >로맨스/멜로</option>
                                <option value="MVO_009" >기타</option>
                                <option value="MVO_011" >성인영화</option>
						</select>
						<select name="code_DRA" class="seller_select mar_rig5" style="display:none;float:left;" >
                                <option value="DRA_001" >한국드라마</option>
                                <option value="DRA_007" >미국드라마</option>
                                <option value="DRA_008" >일본드라마</option>
                                <option value="DRA_009" >중국드라마</option>
                                <option value="DRA_006" >기타</option>
						</select>
						<select name="code_MED" class="seller_select mar_rig5" style="display:none;float:left;" >
                                <option value="MED_001" >예능</option>
                                <option value="MED_005" >유아</option>
                                <option value="MED_003" >스포츠</option>
                                <option value="MED_002" >시사/교양</option>
                                <option value="MED_004" >다큐멘터리</option>
                                <option value="MED_006" >기타</option>
                                <option value="MED_007" >직캠</option>
						</select>
						<select name="code_ANI" class="seller_select mar_rig5" style="display:none;float:left;" >
                                <option value="ANI_001" >코메디</option>
                                <option value="ANI_004" >SF/판타지</option>
                                <option value="ANI_005" >공포/스릴러</option>
                                <option value="ANI_003" >로맨스/연애</option>
                                <option value="ANI_002" >스포츠/액션</option>
                                <option value="ANI_006" >유아</option>
                                <option value="ANI_007" >기타</option>
                                <option value="ANI_008" >+19</option>
						</select>
						<select name="code_DOC" class="seller_select mar_rig5" style="display:none;float:left;" >
                                    <option value="DOC_001" >만화</option>

                                    <option value="DOC_005" >소설</option>

                                    <option value="DOC_002" >BL 만화</option>

                                    <option value="DOC_003" >+19 만화</option>

                                    <option value="DOC_006" >+19 소설</option>


                                    <option value="DOC_004" >기타</option>

						</select>
						<select name="code_ETC" class="seller_select mar_rig5" style="display:none;float:left;" >
                                <option value="ETC_001" >이미지</option>
                                <option value="ETC_002" >게임</option>
                                <option value="ETC_003" >교육</option>
                                <option value="ETC_004" >유틸리티</option>
                                <option value="ETC_005" >기타</option>
						</select>
						<select name="code_FRE" class="seller_select mar_rig5" style="display:none;float:left;" >
                                    <option value="FRE_001" >무료음원</option>


						</select>
						<select name="code_ADT" class="seller_select mar_rig5" style="display:none;float:left;" >
                                    <option value="ADT_001" >실시간</option>




						</select>
					</td>
					<td class="td_line alignL" colspan="2">
						<input type="checkbox" name="flag_adult" value="1" class="mar_top3"  id="adultCheckBoxArea">
						<img src="//ximage.sharebox.co.kr/images/icon/icon_upadt.png" class="mar_left5 mar_top3" id="adultCheckBoxImg">
						<span style="display:none;" id="span_new" ><input type="checkbox" name="flag_new" class="mar_top3 mar_left10">
							<img src="//ximage.sharebox.co.kr/images/icon/icon_uphot_n.png" class="mar_left5 mar_top3"> 							
							   <div id="uptip_layerr">
									<div class="up_tip ">
									<p>최신영화는 업로드 기준일 <span>제작년도/개봉일 1년전 컨텐츠만 해당</span> 됩니다. <br>그  <span>이전 자료는 제재 대상</span> 입니다.</p>		
								</div>
								</div>
						</span>			

					
					</td>
					<td class="td_line tit td_lineL">파일용량</td>
					<td class="td_line alignL" id="printSize">0.0B</td>
				</tr>
			</table>
		</div>

	    <!-- 업로드 파일 추가를 위한 Form S -->
		<div class="popup_seller_s">
			<div  id="divUploadIng" style="position:absolute; top:-250px; left:280px;"><!-- <img src="/images/storage/upload_ing.gif" border="0"> --></div>
			<table width="100%"  align="center" style="margin-top:10px;display:;" class="tb">
				<tr>
					<td width="100%" >
                        <div class="flotit">* 업로드할 파일 및 폴더를 선택 하세요.</div>
                        <div class="floR"><input type="button" class="btn_colS" value="선택파일 삭제" id="btnDelItem"></div>
                        <div class="floR"><input type="button" class="btn_colB" value="파일/폴더 등록" id="btnSelect"></div>
                        <div class="up_list">
                            <ul id="upload_file_list" name="upload_file_list" style="list-style: none"></ul>
                        </div>
					</td>
				</tr>
			</table>
		</div>
        <!-- 업로드 파일 추가를 위한 Form E -->

		<table width="95%" align="center" style="margin-top:10px; background-color:#FFFFFF;">
			<tr>
				<td>
					<textarea name="contents" id="contents" rows="5" cols="45" class="seller_input" style="width:100%; height:350px; display:;"></textarea>
					<script type="text/javascript">
                        var oEditors = [];

                        nhn.husky.EZCreator.createInIFrame({
                            oAppRef: oEditors,
                            elPlaceHolder: "contents",
                            sSkinURI: "/cscenter/editer/SmartEditor2Skin.html",
                            htParams : {
                                bUseToolbar : true,				// 툴바 사용 여부 (true:사용/ false:사용하지 않음)
                                bUseVerticalResizer : true,		// 입력창 크기 조절바 사용 여부 (true:사용/ false:사용하지 않음)
                                bUseModeChanger : true,			// 모드 탭(Editor | HTML | TEXT) 사용 여부 (true:사용/ false:사용하지 않음)
                                fOnBeforeUnload : function(){
                                    //alert("완료!");
                                }
                            }, //boolean
                            fOnAppLoad : function(){
                                //예제 코드
                                oEditors.getById["contents"].exec("PASTE_HTML", [""]);
                            },
                            fCreator: "createSEditor2"
                        });

                        function pasteHTML(str) {
                            var sHTML = str;
                            oEditors.getById["contents"].exec("PASTE_HTML", [sHTML]);
                        }

                        function showHTML() {
                            var sHTML = oEditors.getById["contents"].getIR();
                            alert(sHTML);
                        }

                        var uploading = 0 ;
                        function submitContents() {
                            if(uploading > 0) {
                                alert('연속 클릭 방지.');
                                setTimeout(function() {
                                    uploading = 0 ;
                                }, 2000);
                                return false;
                            }

							var temp = jQuery('#mmsv_files').val();
							var tempArr = temp.split("<>");
							var resultArr = tempArr.filter((v, i) => tempArr.indexOf(v) === i);
							$('#mmsv_files').val(resultArr.join("<>"));
							if( !$('#mmsv_files').val()) $('#filepath').val('');
                            oEditors.getById["contents"].exec("UPDATE_CONTENTS_FIELD", []);	// 에디터의 내용이 textarea에 적용됩니다.

                            if(jQuery('#contents').val().length < 30) {
                                if(!confirm('컨텐츠 상세설명이 부실할 경우\n\n운영팀으로부터 경고나 제재를 받을수도 있습니다.     \r\n\r\n계속 진행하시겠습니까?')) {
                                    return false;
                                }
                            } 

                            if(jQuery('#title').val().indexOf('sora') > 0) {
                                alert("sora는 제목에 포함 될 수 없습니다.");
                                jQuery("#title").focus();
                            } else if(jQuery('#contents').val().indexOf('sora') > 0) {
                                alert("sora는 본문에 포함 될 수 없습니다.");
                                jQuery("#contents").focus();
                            } else if(jQuery('#code_cate').val() == '') {
                                alert("대분류를 선택해주세요.");
                                jQuery("#code_cate").focus();
                            } else if(jQuery('#code').val() == '') {
                                alert("소분류를 선택해주세요");
                                jQuery("#code").focus();
                            } else if(jQuery('#title').val() == '') {
                                alert("제목을 10자 이상으로 입력해주세요");
                                jQuery("#title").focus();
                            } else if(jQuery('#filepath').val() == '') {
                                alert("파일을 선택해주세요.");
                            } else {
                                try {
                                    var f = document.base_form;
                                        uploading = 1;
                                        f.todo.value = "upload_exec";
                                        f.submit();
                                } catch(e) {}
                            }
                        }

                        function setDefaultFont() {
                            var sDefaultFont = '궁서';
                            var nFontSize = 24;
                            oEditors.getById["contents"].setDefaultFont(sDefaultFont, nFontSize);
                        }

                        code_cate_select();
					</script>
				</td>
			</tr>
		</table>

        <div class="seller_txtinfo ">
            <span class="fontRed fontSpacing pad_left10">- 아동/청소년이용음란물을 제작/배포/소지한 자는 「아동  청소년의 성보호에 관한 법률」 제11조에 따라 형사처벌을 받을 수 있습니다. </span><br>
            <span class="fontRed fontSpacing pad_left10">- 불법 촬영물을 웹하드에서 업/다운로드 하는 것은 관련 법률에 근거하여 처벌 받을 수 있습니다.</span>
        </div>

		<div class="seller_btn">
            <img src="//ximage.sharebox.co.kr/images/btn/btn_uproadB.gif" style="cursor:pointer" id="uploadBtn" onClick="submitContents();">&nbsp; &nbsp;
            <img src="//ximage.sharebox.co.kr/images/btn/btn_cancleB.gif" border="0" style="cursor:hand" onclick="history.back();">
        </div>
    </div>
</form>
<iframe name='execFrame' src='/append/blank.php' width='0' height='0' frameborder='0'></iframe>
</body>
</html>

<script>
    var g_UploadList = [];
    const _PORT = 20710;
	var x = 0;

    $(document).ready(function () {
        $("#btnSelect").click(function() {
            request_connect(_PORT);
        });

        $("#uploadBtn").click( function() {
            send_data('start_up',{'servicecode':'1','e_data':$("#param").val()},{'servicecode':'1','e_data':$("#param_jp").val()});
        });

        $("#btnDelItem").click(function () {
            var vLeftUploadList = [];
            var vCountDel = 0;
			var f = document.base_form;

            $("#upload_file_list li").each(function(index, item){
                if($(this).find(":checkbox:eq(0)").is(":checked" ) == true) {
                    vCountDel ++;
                } else {
					if($(this).find(":checkbox:eq(0)").attr("disabled") == "disabled"){
	                    vLeftUploadList.push("folder||"+$(this).text());
					}else{
						vLeftUploadList.push("file||"+$(this).text());
					}
                }
            })
            
            if(vCountDel > 0) {
                represhUploadList(vLeftUploadList);
            }

        })
    });

    function request_connect(v_Port) {
        connect('127.0.0.1',v_Port,'websock_connect_result');

        set_action('connected'          , 'websock_connected');
        set_action('up_start_result'    , 'websock_up_start_result');
        set_action("upload_list_result" , 'websock_upload_list_result');
    }
	
    function selectFolder(e) {
        var theFiles = e.target.files;
        var html = "";
        //var dataIndex = g_UploadList.length;
        for(var i = 0; i < theFiles.length; i++) {
            //g_UploadList[dataIndex++] = theFiles[i].webkitRelativePath;
            html += "<li><input type='checkbox'>"  + theFiles[i].webkitRelativePath + "</li>";
        }

        $("#upload_file_list").append(html);
        //var relativePath = theFiles[0].webkitRelativePath;
        //var folder = relativePath.split("/");
        //alert(folder[0]);

        ////////////////////////////////////
        // call ajax /////////////////////
        //////////////////////////////////
    }

    function represhUploadList(v_UploadList) {


        // arr_mmsvfiles_list = new Array();
        // arr_hashfile_list = new Array();
        var html = "";
		var f = document.base_form;
		var mmsv_files_array = f.mmsv_files.value.split("<>");
		var mmsv_files_temp = new Array();
        var arr_mmsvfiles_list_fun = new Array();
        var arr_hashfile_list_fun = new Array();
        // arr_mmsvfiles_list = new Array();
        // arr_hashfile_list = new Array();
        
		mmsv_files_temp.length = 0;
        plus_size = 0;

        $("#upload_file_list").empty();
        
        $.each(v_UploadList, function(index,value){
			var valueArray = value.split("||");
			for(var i=0; i<mmsv_files_array.length; i++){
				var tempX = mmsv_files_array[i].split("||");
				if( tempX[2] == valueArray[1]){
					mmsv_files_temp.push(mmsv_files_array[i]);
                    arr_mmsvfiles_list_fun.push(arr_mmsvfiles_list[i]);
                    arr_hashfile_list_fun.push(arr_hashfile_list[i]);
                    if(valueArray[0] === 'file') {
                        plus_size += parseInt(tempX[1]);
                    }
				}
			}
			if(valueArray[0] == "folder") html += "<li><input type='checkbox' disabled>"  + valueArray[1] + "</li>";
			else html += "<li><input type='checkbox' id='file"+x+"'><label for='file"+x+"'>"  + valueArray[1] + "</li>";
			x++;
        })
        
		f.mmsv_files.value = mmsv_files_temp.join("<>");
        arr_mmsvfiles_list = arr_mmsvfiles_list_fun;
        arr_hashfile_list = arr_hashfile_list_fun;
        f.size.value = plus_size;
        $('#printSize').html(parseSize(f.size.value,2));
        f.cash.value = sizeTomega(f.size.value);
        $("#upload_file_list").append(html);
    }

    function websock_connect_result(v_bResult, v_Port, v_Stop) {
        if(!v_bResult) {
            if(v_Stop) {
                alert("업로드 프로그램을 수동설치 후 이용해주세요.");
                return;
            }    

            //connect('127.0.0.1',v_Port,'websock_connect_result');
        } else {
            //alert('conn_success');
            send_data('upload_list', {'servicecode':'1'});
        }
    }

    function websock_connected(v_Data) {
        //alert("connected");
        enableButton("#uploadBtn", true);
    }

    function websock_up_start_result(v_Data) {
        var vRecvData = JSON.parse(v_Data);

        enableButton("#uploadBtn", true);
        if(vRecvData.result != "ok") {
            alert("start failed");
        }
    }

    var plus_size = 0;
    var arr_files_list = new Array();
    var arr_mmsvfiles_list = new Array();
    var arr_hashfile_list = new Array();
    var fileNoStr = new Array();
	arr_files_list.length = 0;
	arr_mmsvfiles_list.length = 0;
	arr_hashfile_list.length = 0;
	fileNoStr.length = 0;

    function websock_upload_list_result(v_Data) {
        /// json format
        /*files: Array(3)
        0:
        file: "C:/Users/young/Desktop/쉐어박스/원피스 One Piece - 994화 (1280x720)/[SubsPlease] One Piece - 994.mkv"
        md5: "afc55732cb54d7fb3f8636792519b905"
        size: "742641783"
        1: {file: 'C:/Users/young/Desktop/쉐어박스/원피스 One Piece - 994화 (1280x720)/[SubsPlease] One Piece - 994.smi', md5: '34f1c54edbef73fab5bbad524ec3a965', size: '38189'}
        2: {file: 'C:/Users/young/Desktop/쉐어박스/원피스 One Piece - 994화 (1280x720)/원피스 One Piece - 994화 (1280x720).zip', md5: '6091f57599bf356b0cdf4cb15c0954d8', size: '740321536'}
        folder: "C:/Users/young/Desktop/쉐어박스/원피스 One Piece - 994화 (1280x720)/"*/

        //$("#upload_file_list").empty(); // 넣기 전에 데이터 초기화
        
        var vRecvData = JSON.parse(v_Data);
        var vDecodeData = fromHex(vRecvData.result);
        var vJsonData = JSON.parse(vDecodeData);
        var isNaming = false;

        var html = "";

        var f = document.base_form;

        var cate_list = ['ETC', 'ADT'];
        var cate_list2 = ['ETC_004'];
        var cate_list3 = ['ETC_001'];
        var zip = ['.zip', '.ogg', '.egg', '.alz', '.rar', '.jar', '.lzh', '.tar', '.tbz', '.tgz', '.iso', '.gz', '.xz', '.exe', '.7z', '.mp3', '.wma', '.ogg'];

        var mmsv_files_list_array = f.mmsv_files.value.split("<>");
        
        if( mmsv_files_list_array[0] != "" ) {
            for(var i = 0; i < vJsonData.list.length; i++) {
                if(vJsonData.list[i].folder != "") {
                    for(var j =0; j < mmsv_files_list_array.length; j++ ){
                        var mmsv_file_array =  mmsv_files_list_array[j].split("||");
                        if(mmsv_file_array[2] === vJsonData.list[i].folder.slice(0, -1)) {
                            isNaming = true;
                            break;
                        }
                    }
                }   
                
                if( vJsonData.list[i].files.length > 0 )
                {
                    for(var j =0; j < mmsv_files_list_array.length; j++ ){
                        var mmsv_file_array =  mmsv_files_list_array[j].split("||");
                        for(var z =0; z < vJsonData.list[i].files.length; z++ ){   
                            if(mmsv_file_array[2] === vJsonData.list[i].files[z].file) {
                                isNaming = true;
                                break;
                            }
                        }           
                    }
                }

                if( isNaming === true ) {
                    alert("중복된 이름의 파일 혹은 폴더가 존재합니다.")
                    return false;
                }
            }
        }

        for(var i = 0; i < vJsonData.list.length; i++) {
            if(vJsonData.list[i].folder != "") {
                html += "<li><input type='checkbox' disabled>" + vJsonData.list[i].folder + "</li>";

                //html += "<li>" + vJsonData.list[i].folder + "</li>";

                f.filetype.value = 'folder';

                var strFile = '';
                strFile = vJsonData.list[i].folder.split('/');
                strFile = strFile[strFile.length - 2];

                f.filename.value = strFile;
                f.filepath.value = vJsonData.list[i].folder;

                var strFolder = vJsonData.list[i].folder.slice(0, -1);

                var mmsvFile = '-1||-1||'+strFolder;
                fileNoStr.push(strFile);
                arr_mmsvfiles_list.push(mmsvFile);
            } else {
                if(f.filetype.value == '' || f.filetype.value != 'folder') {
                    f.filetype.value = 'file';
                }
            }

            if(vJsonData.list[i].files.length > 0) {
                for(var j = 0; j < vJsonData.list[i].files.length; j++) {
                    // 기존에 등록된 file name이 있는지 체크
                    

					if(j==0 && f.filetype.value!='folder'){
						var fileNameArr = vJsonData.list[i].files[j].file.split("/");
						var strFileName = fileNameArr[(fileNameArr.length)-1].split(".");
						var resultName = "";
						for(x=0; x<(strFileName.length)-1; x++){
							if(x == (strFileName.length)-2) resultName += strFileName[x]; else resultName += strFileName[x]+'.';
						}

						if(!$('#title').val()) $('#title').val(resultName);
					}
                    html += "<li><input type='checkbox' id='file"+x+"'><label for='file"+x+"'>" + vJsonData.list[i].files[j].file + "</label></li>";
					x++;
                    //html += "<li>" + vJsonData.list[i].files[j].file + "</li>";

                    arr_files_list[j] = vJsonData.list[i].files[j].file;
                    var strFile = '';
                    strFile = arr_files_list[j].split('/');
                    strFile = strFile[strFile.length - 1];

                    if(f.filetype.value == 'folder') {
                        var f_size = vJsonData.list[i].files[j].size;
                        var f_hash = vJsonData.list[i].files[j].md5;
                        var hash_file = f_hash + '_' + f_size;
                        arr_hashfile_list.push(hash_file);

                        var strFolder = vJsonData.list[i].folder.slice(0, -1);

                        var mmsvFile = strFolder+'||'+vJsonData.list[i].files[j].size+'||'+vJsonData.list[i].files[j].file;
                    } else {
                        var f_size = vJsonData.list[i].files[j].size;
                        var f_hash = vJsonData.list[i].files[j].md5;
                        var hash_file = f_hash + '_' + f_size;
                        arr_hashfile_list.push(hash_file);

                        f.filename.value = strFile;

                        if(j == 0) {
                            f.filepath.value = vJsonData.list[i].files[j].file;
                        }

                        var mmsvFile = '-1||'+vJsonData.list[i].files[j].size+'||'+vJsonData.list[i].files[j].file;
                    }
                    
                    fileNoStr.push(strFile);
                    arr_mmsvfiles_list.push(mmsvFile);

                    plus_size += parseInt(vJsonData.list[i].files[j].size);

                    if(jQuery.inArray($('#code_cate').val(), cate_list) > -1) {
                        strFile = strFile.toLowerCase();

                        for(var p = 0; p < zip.length; p++) {
                            if(strFile.lastIndexOf(zip[p]) > -1) {
                                if(jQuery.inArray($('#code').val(), cate_list2) > -1 && (zip[p] == '.egg' || zip[p] == '.iso')) {
                                } else {
                                    if(jQuery.inArray($('#code').val(), cate_list3) > -1 && zip[p] == '.zip') {
                                    } else {
                                        alert('업로드하시는 파일중 압축파일이 있어 파일을 제외 후 업로드 하기시 바랍니다.['+zip[p]+']\n\nzip, ogg, alz, rar, jar, lzh, tar, tbz, tgz, gz, xz, exe, 7z, mp3, wma는 업로드 할 수 없습니다.');
                                        return 0;
                                    } 
                                }
                            }
                        }
                    }
                }
            }

            jQuery.ajax({
                type: "POST",
                url: "/storage/storage.php",
                async: true,
                data: {
                    "todo" : "uploadFileNameChk",
                    "cate" : $('#code_cate').val(),
                    "fileNoStr" : fileNoStr
                },
                dataType:'json',
                success : function(parseData) {
                    if(parseData.state == 'fails') {
                        alert('파일에 금지 단어가 포함되어 있습니다.(금지어 : ' + parseData.data + ')');
                        $('#printSize').html("0.0B");
                        f.cash.value = "";
                        $("#upload_file_list").empty();
                        return 0;
                    }
                }
            });
        }

        if(plus_size > 32212254720) {
			alert('컨텐츠당 최대 30기가까지 업로드가 가능합니다.\r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.');

			return 0;
		}

        f.hash_filename.value = ',,'+arr_hashfile_list; //해시값 체크

        f.mmsv_files.value = arr_mmsvfiles_list.join("<>");
        f.size.value = plus_size;
        $('#printSize').html(parseSize(f.size.value,2));

        f.cash.value = sizeTomega(f.size.value);

        $("#upload_file_list").append(html);
    }

    function sizeTomega(size) {
        var mega = Round(size / 1045576 , 0 ,''); //메가로 변경
		var permWonMin = Math.round(mega / 10);
		permWonMin = Math.round(permWonMin / 10)*10; //정수형 첫째자리 처리

		if(permWonMin < 10) {
			permWonMin = 10;
		}

        return permWonMin;
    }

    function enableButton(v_id, v_enabled) {
        var vEnable = !v_enabled;
        $(v_id).attr("disabled",vEnable);
    }

    function fromHex(h) {
        var s = ''
        for(var i = 0; i < h.length; i+=2) {
            s += String.fromCharCode(parseInt(h.substr(i, 2), 16));
        }
        return decodeURIComponent(escape(s));
    }

</script>