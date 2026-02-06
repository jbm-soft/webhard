
<!DOCTYPE HTML PUBLIC"-//W3C//DTD HTML 4.0 Transitional//EN">
<html>
<head>
<meta http-equiv="Content-Script-Type" content="text/javascript" />
<meta http-equiv="Content-Style-Type" content="text/css" />
<meta http-equiv="content-type" content="text/html; charset=EUC-KR">
<title>SmartFile - 스마트한 파일공유</title>
<link rel="stylesheet" type="text/css" href="/css/style.css?ver=20251123" />
<script type="text/javascript">
var Ymd = '2025/11/23';
</script>
<script src="https://code.jquery.com/jquery-3.5.1.min.js"></script>

<style>
.text_index {float:left;padding:3px 0 0 4px;border:1px solid #A8A7A7;width:581px; height:20px; font-size:12px;color:#444444;font-family:돋움;}
a.gray_link:link,a.gray_link:visited,a.gray_link:active{font-size:11px;color:#999999;text-decoration:none;}
a.gray_link:hover{text-decoration:underline;}
*{margin:0; padding:0;}
body{_text-align:center;background-color:#fff;}
body { 
overflow: -moz-scrollbars-vertical;
overflow-x: hidden;
}
div,ul,li,td{margin:0; padding:0; font-size:12px; font-family:"돋움", Dotum;}
img{border:none;}
.t_gray {font-size:11px;color:#999999;padding-bottom:13px;}
.fl_left td{float:left;}
</style>


<script>
$(function(){

    $('#category1').on('change', function(){

        var categorys    = Array();
            categorys['MVO'] = Array( 'MOV_109|HD고화질', 'MVO_001|최신/미개봉', 'MVO_002|한국영화', 'MVO_003|공포/스릴러', 'MVO_004|SF/판타지', 'MVO_005|코미디', 'MVO_006|액션', 'MVO_007|멜로', 'MVO_008|드라마', 'MVO_009|가족/유아', 'MVO_101|일반' );
            categorys['DRA'] = Array( 'DRA_001|미니시리즈', 'DRA_002|시트콤', 'DRA_003|연속극', 'DRA_004|사극', 'DRA_005|미국드라마', 'DRA_006|일본드라마', 'DRA_007|중국드라마', 'DRA_009|일반' );
            categorys['MED'] = Array( 'MED_001|오락', 'MED_002|교양', 'MED_003|스포츠', 'MED_004|다큐멘터리', 'MED_005|가족/유아', 'MED_008|e-스포츠', 'MED_007|해외/쇼프로', 'MED_006|일반' );
            categorys['GME'] = Array( 'GME_001|액션', 'GME_002|전략/시뮬', 'GME_003|롤플레잉', 'GME_004|어드벤쳐', 'GME_005|스포츠', 'GME_006|가족/유아', 'GME_007|고전', 'GME_008|일반' );
            categorys['ANI'] = Array( 'ANI_007|최신/방영중', 'ANI_001|코미디', 'ANI_002|액션', 'ANI_003|연애', 'ANI_004|SF/판타지', 'ANI_005|공포/스릴러', 'ANI_006|가족/유아', 'ANI_008|스포츠', 'ANI_010|극장판/OVA', 'ANI_009|일반' );
            categorys['UTL'] = Array( 'UTL_001|편집도구', 'UTL_003|그래픽', 'UTL_004|운영체제', 'UTL_005|프로그래밍', 'UTL_006|사운드', 'UTL_008|시스템', 'UTL_010|일반' );
            categorys['CAT'] = Array( 'CAT_001|코미디', 'CAT_002|액션', 'CAT_003|연애', 'CAT_004|순정', 'CAT_005|SF/판타지', 'CAT_006|공포/스릴러', 'CAT_007|가족/유아', 'CAT_008|일반' );
            categorys['DOC'] = Array( 'DOC_001|일반', 'DOC_002|전자/오디오북', 'DOC_003|교양', 'DOC_004|유아', 'DOC_005|잡지' );
            categorys['PTB'] = Array( 'PTB_007|전체호환', 'PTB_001|PSP', 'PTB_003|PMP', 'PTB_004|기타' );
            categorys['EDU'] = Array( 'EDU_001|어학', 'EDU_002|컴퓨터일반', 'EDU_003|초,중,고학습', 'EDU_006|자격증', 'EDU_004|유아', 'EDU_005|일반', 'EDU_007|EBS' );
            categorys['IMG'] = Array( 'IMG_001|일반', 'IMG_002|배경', 'IMG_003|성인' );
            categorys['ADT'] = Array( 'ADT_001|일반' );

        var category1 = $(this).val();

        $('#category2').find('option:not(:first)').remove();

        var sCate2 = categorys[ category1 ];

        if( typeof( sCate2 ) != 'undefined' )
        {
            for(var i = 0; i < sCate2.length; i++){
                var sTmp = sCate2[i].split('|');
                var sOpt = sTmp[0];
                var sVal = sTmp[1];
                var option = $( "<option value='" + sOpt + "'>" + sVal + "</option>" );
                $('#category2').after().append(option);
            }
        }

        if( category1 == 'CAT' || category1 == 'DOC' )
        {
            $('#comic_desc').css('display', 'block');
            $('#cash').removeAttr('readonly');
        }
        else{
            $('#comic_desc').css('display', 'none');
            $('#cash').attr('readonly', true);
        }

    });

    $('#copyrightsearch').click(function(){
        var pop = window.open( '/copy/copyright02.html', 'copy', 'width=820,height=700,scrollbar=yes' );
        pop.focus();
    });

    $('#itemBuy').click(function(){
        var pop = window.open( '/mypage/pop_item_buy.htm?mode=3', 'item', 'width=350,height=330,scrollbars=no' );
        pop.focus();
    });

    });
</script>

</head>
<body>

<div class="upload_table">
    <table border="0" cellpadding="0" cellspacing="0" width="836px" height="45" >
        <tr>
                <td width="150"><img src="//img.smartfile.co.kr/upload/n_uplogo.gif"></td>
                <td class="t_gray" valign="bottom"></td>
                <td align="right" valign="bottom" style="padding:0 0 10px 0;">
                    <img src="//img.smartfile.co.kr/upload/n_upbtn1.gif" style="cursor:pointer" id="copyrightsearch">
                    <img src="//img.smartfile.co.kr/upload/n_upbtn2.gif" style="cursor:pointer" id="itemBuy">
                </td>
        <tr>
            <td colspan="3" bgcolor="#595959" height="2"></td>
        </tr>
    </table>
    <!-- up Box -->

    <!-- contents -->
    <table border="0" cellpadding="0" cellspacing="0" width="768" height="40">
        <tr style="vertical-align:middle">
            <td width="190px" height="30">
                <select name="category1" id="category1" style="width:85px;margin-right:5px;" class="input_box" required itemname="대분류">
                <option value="">대분류</option>
                    <option value='' selected>전체</option><option value='MVO'>영화</option><option value='DRA'>드라마</option><option value='MED'>동영상</option><option value='GME'>게임</option><option value='ANI'>애니</option><option value='UTL'>유틸</option><option value='CAT'>만화</option><option value='DOC'>도서</option><option value='PTB'>휴대기기</option><option value='EDU'>교육</option><option value='IMG'>이미지</option><option value='ADT'>성인</option>                </select>
                <select name="category2" id="category2" required_chk="" itemname="소분류" style="width:85px;" class="input_box">
                    <option value="">소분류</option>
                </select>
                <input type="checkbox" name="is_adult" id="is_adult" value="1">&nbsp;<img src="//img.smartfile.co.kr/t19.gif" width="13" height="13" align="absmiddle">성인&nbsp;
                <input type="checkbox" name="emPreview" id="emPreview" value="Y" checked>&nbsp;영상미리보기
            </td>
        </tr>
        <tr>
            <td>
                <input type="text" name="title" id="title" class="text_index" style="border-color:#3CB9FF; backposition:center; width: 836px;height:auto; line-height:normal; padding:.8em .5em; margin-bottom: 5px;"  placeholder="제목은 한글 35자 또는 영문 70자 내로 작성해 주세요." >
                <div style="clear:both;margin:5px 0;padding-top:2px;"><span style="color:#9d9d9d">제목작성시 특수문자 사용을 제한합니다. 사용가능한 특수문자 : [ ] ( ) - .<br>제목은 사용자들이 알기 쉬운 원제목 작성을 원칙으로 하며, 관리자에 의해 임의로 변경될 수 있습니다.</span></div>
            </td>
        </tr>
    </table>
    <table border="0" cellpadding="0" cellspacing="0" width="768" height="40" style="margin-top:10px;">
        <tr>
            <td height="64" width="230">
                <table border="0" cellpadding="0" cellspacing="0" width="230" style="width: 230px;">
                    <tr>
                        <td>
                            <a href="javascript:;"><img src="//img.smartfile.co.kr/upload/n_upfile.gif" id="selectFile"></a>
                        </td>
                        <td>
                            <a href="javascript:;" ><img src="//img.smartfile.co.kr/upload/n_upfolder.gif" id="selectFolder"></a>
                        </td>
                    </tr>
                </table>
            </td>
            <td>
                <table border="0" cellpadding="0" cellspacing="0" width="550" style="width: 600px;">
                    <tr>
                        <td colspan="2" height="25" valign="bottom">
                                                        <select id="userUploadList" style="background-color:#EEEEEE;width:607px;height:auto; line-height:normal; padding:.5em .5em .3em .5em; height:25px" multiple ></select>
                        </td>
                    </tr>
                    <tr>
                        <td valign="bottom" height="25" style="color: #ACACAC;">포인트 설정 
                                                    <input type="text" name="cash" id="cash" required itemname="포인트" numeric class="input_box02" style="width:57px;height:auto; line-height:normal; padding:.3em .5em .1em .5em;" readonly value="0"> <b style="width:150px;color:#A0A0A0;position: absolute;padding:4px 2px;">P <span id="comic_desc" style="
                        position:absolute; bottom:5px; left:15px; color:red; display:none"> &lt; 금액 수동설정 가능</span></b>
                                                </td>
                    </tr>
                </table>
            </td>
        </tr>
        <tr>
            <td colspan="2">
                <textarea id="summernote"></textarea>
                <input type="hidden" name="link_idx" id="link_idx" value="" />
            </td>
        </tr>
        <tr>
            <td colspan="2" align="center" height="50" valign="bottom">
            <img id='upload_btn_00' src="//img.smartfile.co.kr/upload/n_up_submit.gif" alt="등록하기" hspace="3"></td>
        </tr>
    </table>
</div>

<link href="https://stackpath.bootstrapcdn.com/bootstrap/3.4.1/css/bootstrap.min.css" rel="stylesheet">
<script src="https://code.jquery.com/jquery-3.5.1.min.js"></script>
<script src="https://stackpath.bootstrapcdn.com/bootstrap/3.4.1/js/bootstrap.min.js"></script>

<!-- include summernote css/js -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/2.4.0/socket.io.js" integrity="sha512-Y8KodDCDqst1e8z0EGKiqEQq3T8NszmgW2HvsC6+tlNw7kxYxHTLl5Iw/gqZj/6qhZdBt+jYyOsybgSAiB9OOA==" crossorigin="anonymous"></script>
<link href="https://cdn.jsdelivr.net/npm/summernote@0.8.18/dist/summernote.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/summernote@0.8.18/dist/summernote.min.js"></script>
<script src="/js/customer_note.js"></script>
<script src="/js/uContents.js?ver=1763823639"></script>
</body>
</html>