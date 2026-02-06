
if(GetCookie('grade') < 1) {
	alert('업로드는 판매자 등록 후 이용이 가능합니다.     ');
	self.opener=self;window.close();
	window.self.close();
}

var submitcnt=0;

function isNum(e) {
	if ((event.keyCode >= 45 && event.keyCode <= 57) || (event.keyCode >= 96 && event.keyCode <= 105) || event.keyCode == 8|| event.keyCode==13 || event.keyCode==9) return true;
	else return false;
}

function controlTable(v)
{
	var sizeHeight = document.getElementById('content_height').offsetHeight;

	if(v == 'd') {
		document.getElementById('content_height').style.height = sizeHeight+300;
	}
	else if(v == 'u') {
		document.getElementById('content_height').style.height = sizeHeight-300;
	}
}

// 이미지 파일 체크
function imgCheck(contents)
{
	var filter = /^(.*)src=\"(.*).(jpg|gif|JPG|GIF)(.*)$/m
	var split_data = contents.split('IMG');
	var yearStr = '2025';
	var monthStr = '11';
	var dayStr = '24';

	for (var i=0; i<split_data.length; i++)
	{
		var strings = split_data[i];
		var stringsArr = strings.match(filter);
		if(stringsArr != null)
		{
			var imgUrl = stringsArr[2];

			if(imgUrl.indexOf('upimg.filejo.com/main/data/_tmp')>0)
			{
				return 0;
			}
			else if(imgUrl.indexOf('upimg.filejo.com/main/data')>0)
			{
				var urlSplit = imgUrl.split('/');

				if(urlSplit[5] != yearStr) {
					return 1;
				}

				if(urlSplit[6] != monthStr) {
					return 1;
				}

				var date_ = parseInt(urlSplit[8]);
				var today_date_ = parseInt(dayStr);

				//3일의 여유를 두기위해 작업
				if( date_ < today_date_ - 3 ) {
					return 1;
				}
			}
			else
			{
				return 2;
			}
		}
	}

	return 0;
}

function fileboxLink() {
	editor.document.body.focus();
	var sel = editor.document.selection.createRange();
    editor.document.body.innerHTML = myeditor.outputBodyHTML() + "<a href='//filejo.com/' onclick=\"moveFileBoxNick('');return false\">http://filejo.com/</a>";
}

// 등록처리 체크 함수
function uploadFrmCheck()
{
	var f = document.frm;
	var content = myeditor.outputBodyHTML();

	///점검시
	//alert ('시스템 점검중입니다. 불편을 드려 죄송합니다');
	//return false;

	var filter = /^[a-zA-Z0-9ㄱ-힣\-\.\_\,\ \~\(\)\[\]\<\>\'\/\:\?\+\&\%\!]+$/;			//영문한글숫자 몇개의 특수문자만 허용
	
	/*
	if(imgCheck(content) == 1) {
		alert('파일조에서는 타 사이트의 내용을 직접 링크 및 이미지를 복사하실 수 없으며     \r\n\r\n타회원께서 등록하신 컨텐츠의 등록정보 또한 복사를 하실 수 없습니다.');
		return false;
	}

	if(imgCheck(content) == 2) {
		alert('파일조에서는 타 사이트의 내용을 직접 링크 및 이미지를 복사하실 수 없으며     \r\n\r\n타회원께서 등록하신 컨텐츠의 등록정보 또한 복사를 하실 수 없습니다.');
		return false;
	}
	*/

	var msg_length = myeditor.ContentLength();

	if(f.mmsv_upload_list.options.length > 101) {
		alert('컨텐츠의 파일갯수가 너무 많습니다.     \r\n압축 등으로 파일갯수를 50개 이하로 묶어서     \r\n등록해주시기 바랍니다.');
		return false;
	}

	if(f.title.value.length < 4) {
		alert('제목은 4자 이상 입력해주세요!     ');
		f.title.focus();
		return false;
	}

	/*
	for(var i=0; i < ban_str.length; i++)
	{
		if(f.title.value.indexOf(ban_str[i]) != -1) {
			alert('\r\n             제목에 금지 단어가 포함되어 있습니다.('+ban_str[i]+')  \r\n\r\n※이미지를 스크랩하여 추가 할 경우 등록이 되지 않을 수 있습니다.   ');
			f.title.focus();
			return false;
		}
	}
	*/

	for(var i=0; i < copy_str.length; i++) {
		if(myeditor.outputBodyHTML().indexOf(copy_str[i]) != -1) {
			alert('\r\n             내용에 금지 단어가 포함되어 있습니다.('+copy_str[i]+')  \r\n\r\n※이미지를 스크랩하여 추가 할 경우 등록이 되지 않을 수 있습니다.   ');
			return false;
		}
	}	

	for(var i=0; i < ban_str.length; i++) {
		if(f.title.value.indexOf(ban_str[i]) != -1) {
			alert('제목에 금지 단어가 포함되어 있습니다.('+ban_str[i]+')');
			f.title.focus();
			return false;
		}
	}
	if(!filter.test(f.title.value)) {
		alert('제목에는 특수문자를 입력하실수 없습니다.     ');
		f.title.focus();
		return false;
	}

	if(!f.mmsv_files.value) {
		alert('파일 또는 폴더를 업로드 해주세요.     ');
		return false;
	}


	//20190125 추가
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'exe' || filechk=='EXE') {
		alert('실행 파일은 업로드 할 수 없습니다.');
		return false;
	}	

	// MP3 파일체크
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'MP3' || filechk=='mp3') {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}	

	if(filechk == 'SCR' || filechk=='scr') {
		alert('SCR 파일은 업로드 할 수 없습니다.');
		return false;
	}

	if(filechk == 'LNK' || filechk=='lnk') {
		alert('LNK 파일은 업로드 할 수 없습니다.');
		return false;
	}



	var denyFileCnt = 0;
	var chkFiles = f.mmsv_files.value.split('<>');
	for(var i in chkFiles) {
		var chkFile = chkFiles[i].split('||');
		if( chkFile[2].split('.').pop() == 'egg' || chkFile[2].split('.').pop() == 'EGG' || chkFile[2].split('.').pop() == 'zip' || chkFile[2].split('.').pop() == 'ZIP'  || chkFile[2].split('.').pop() == '7z' || chkFile[2].split('.').pop() == '7Z') {	
			denyFileCnt++;
		}
	}
	if(denyFileCnt > 0) {
		alert('압축 파일은 업로드 할 수 없습니다.');
		return false;
	}

	if(!f.code_cate.value) {
		alert('대분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

	if(!f.code.value) {
		alert('소분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

	if(!f.cash.value) {
		alert('판매금액을 입력해주세요.     ');
		f.cash.focus();
		return false;
	}

	/*
	if(GetCookie('grade')=='1'){		//5등급일때
		if(f.cash.value >= 1000){
			//alert('안전한 컨텐츠 거래를 위해 5등급은 고가 컨텐츠 등록시 운영진의 승인을 받아야합니다.     \r\n\r\n최소금액으로 설정하신 후 운영진에게 1:1상담을 통해 해당 컨텐츠의     \r\n\r\n희망 금액과 사유를 적어주시면 확인 후 승인해드리겠습니다.     \r\n');
			return false;
		}
	}
	*/

	if(f.cash.value%10) {
		alert('판매금액은 10캐시 이상, 10캐시 단위로만 입력이 가능합니다.     ');
		f.cash.focus();
		return false;
	}


	//-----------------------------------------
	// 1기가 = 1,073,741,824 bite
	// 20기가 = 1073741824 * 20 = 21474836480
	// 50기가 = 1073741824 * 50 = 53687091200
	//-----------------------------------------
	if(f.size.value > 53687091200) {
		alert('컨텐츠당 최대 50기가까지 업로드가 가능합니다.     \r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.     ');
		return false;
	}

	var mega = Round(f.size.value / 1045576 , 0 ,'') //메가로 변경
	var permWonMin = Math.round(mega/10);
	var permWonMin = Math.round(permWonMin/10)*10;//정수형 첫째자리 처리
	if(permWonMin < 10) var permWonMin = 10;

	var user_id = f.user_id.value;
	if(user_id!='ntrend1' && user_id!='ntrend2' && user_id!='zldnl')
	{	
		if(GetCookie('grade')=='1')
		{
			if(f.cash.value != permWonMin) {
				alert('5등급은 판매금액이 기본포인트로 설정되며 변경할 수 없습니다.     \r\n');
				return false;
			}
		}
		else
		{
			if(f.cash.value < permWonMin) {
				alert('포인트는 파일크기별로 책정되므로, 포인트는 10P 단위로 '+permWonMin+'P 이하로 입력하실 수 없습니다.');
				return false;
			}
		}
	}

	if(msg_length < 20) {
		if(!confirm('등록정보가 부실할 경우 (예:설명 2줄 이하등)     \r\n운영팀으로부터 경고나 제재를 받을수도 있습니다.     \r\n\r\n계속하시겠습니까?')) {
			return false;
		}
	}

	f.contents.value=content;		

	if(submitcnt < 1)
	{
		if(!confirm('입력하신 내용을 등록하시겠습니까?     ')) {
			return false;
		}
		else {
			$('uploadBtn').innerHTML='';
			$('divUploadIng').style.display='';
			submitcnt++;
		}
	}
}

// 등록처리 체크 함수
function uploadFrmCheck1()
{
	var f = document.frm;
	var content = myeditor.outputBodyHTML();

//alert(f.filename.value);
//alert(f.mmsv_files.value);

	///점검시
	//alert ('시스템 점검중입니다. 불편을 드려 죄송합니다');
	//return false;

	//var filter = /^[a-zA-Z0-9ㄱ-힣\-\.\_\,\ \~\(\)\[\]\<\>\'\/\:\?\+\&\%\!]+$/;			//영문한글숫자 몇개의 특수문자만 허용
	var filter = /^[a-zA-Z0-9ㄱ-힣\-\ \.\[\]]+$/;			//영문한글숫자 몇개의 특수문자만 허용
	
	/*
	if(imgCheck(content) == 1) {
		alert('파일조에서는 타 사이트의 내용을 직접 링크 및 이미지를 복사하실 수 없으며     \r\n\r\n타회원께서 등록하신 컨텐츠의 등록정보 또한 복사를 하실 수 없습니다.');
		return false;
	}

	if(imgCheck(content) == 2) {
		alert('파일조에서는 타 사이트의 내용을 직접 링크 및 이미지를 복사하실 수 없으며     \r\n\r\n타회원께서 등록하신 컨텐츠의 등록정보 또한 복사를 하실 수 없습니다.');
		return false;
	}
	*/

	var msg_length = myeditor.ContentLength();

	if(f.mmsv_upload_list.options.length > 101) {
		alert('컨텐츠의 파일갯수가 너무 많습니다.     \r\n압축 등으로 파일갯수를 50개 이하로 묶어서     \r\n등록해주시기 바랍니다.');
		return false;
	}

	if(f.title.value.length < 4) {
		alert('제목은 4자 이상 입력해주세요!     ');
		f.title.focus();
		return false;
	}

	/*
	for(var i=0; i < ban_str.length; i++)
	{
		if(f.title.value.indexOf(ban_str[i]) != -1) {
			alert('\r\n             제목에 금지 단어가 포함되어 있습니다.('+ban_str[i]+')  \r\n\r\n※이미지를 스크랩하여 추가 할 경우 등록이 되지 않을 수 있습니다.   ');
			f.title.focus();
			return false;
		}
	}
	*/

	for(var i=0; i < copy_str.length; i++) {
		if(myeditor.outputBodyHTML().indexOf(copy_str[i]) != -1) {
			alert('\r\n             내용에 금지 단어가 포함되어 있습니다.('+copy_str[i]+')  \r\n\r\n※이미지를 스크랩하여 추가 할 경우 등록이 되지 않을 수 있습니다.   ');
			return false;
		}
	}	

	for(var i=0; i < ban_str.length; i++) {
		if(f.title.value.indexOf(ban_str[i]) != -1) {
			alert('제목에 금지 단어가 포함되어 있습니다.('+ban_str[i]+')');
			f.title.focus();
			return false;
		}
	}
	if(!filter.test(f.title.value)) {
		//alert('제목에는 특수문자를 입력하실수 없습니다.     ');
		alert('사용가능한 특수문자 . 띄어쓰기 [ ] - 를 입력 해주세요.');
		f.title.focus();
		return false;
	}

	if(!f.mmsv_files.value) {
		alert('파일 또는 폴더를 업로드 해주세요.     ');
		return false;
	}


	//20190125 추가
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'exe' || filechk=='EXE') {
		alert('실행 파일은 업로드 할 수 없습니다.');
		return false;
	}	


	// MP3 파일체크
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'MP3' || filechk=='mp3') {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}	

	var denyFileCnt = 0;
	var chkFiles = f.mmsv_files.value.split('<>');
	for(var i in chkFiles) {
		var chkFile = chkFiles[i].split('||');
		if(chkFile[2].split('.').pop() == 'mp3') {	
			denyFileCnt++;
		}
	}
	if(denyFileCnt > 0) {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}


	if(filechk == 'SCR' || filechk=='scr') {
		alert('SCR 파일은 업로드 할 수 없습니다.');
		return false;
	}

	if(filechk == 'LNK' || filechk=='lnk') {
		alert('LNK 파일은 업로드 할 수 없습니다.');
		return false;
	}

	//if(filechk == 'zip' || filechk=='ZIP') {
	//	alert('zip 파일은 업로드 할 수 없습니다.');
	//	return false;
	//}


	if(!f.code_cate.value) {
		alert('대분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

	if(!f.code.value) {
		alert('소분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}



//	20180618 휴대기기 기타 카테고리 egg zip 막음
//	if( (f.code_cate.value == 'PTB' || f.code_cate.value == 'ETC') && (filechk == 'egg' || filechk=='EGG' || filechk=='zip' || filechk=='ZIP')) {
//		alert('egg 파일은 업로드 할 수 없습니다.');
//		return false;
//	}

// 20180618 파일 여러개일 경우 업로드가 가능하여 위에서 아래방식으로 변경함.
	if( f.code_cate.value == 'PTB' || f.code_cate.value == 'ETC' || f.code_cate.value == 'MOV' || f.code_cate.value == 'DRA' || f.code_cate.value == 'MED' || f.code_cate.value == 'ANI' || f.code_cate.value == 'EDU' || f.code_cate.value == 'ADT' || f.code_cate.value == 'UTL') {

		var denyFileCnt = 0;
		var chkFiles = f.mmsv_files.value.split('<>');
		for(var i in chkFiles) {
			var chkFile = chkFiles[i].split('||');
			if( chkFile[2].split('.').pop() == 'egg' || chkFile[2].split('.').pop() == 'EGG' || chkFile[2].split('.').pop() == 'zip' || chkFile[2].split('.').pop() == 'ZIP' || chkFile[2].split('.').pop() == '7z' || chkFile[2].split('.').pop() == '7Z') {	
				denyFileCnt++;
			}
		}
		if(denyFileCnt > 0) {
			alert('압축 파일은 업로드 할 수 없습니다.');
			return false;
		}
	}






	if(!f.cash.value) {
		alert('판매금액을 입력해주세요.     ');
		f.cash.focus();
		return false;
	}

	/*
	if(GetCookie('grade')=='1'){		//5등급일때
		if(f.cash.value >= 1000){
			//alert('안전한 컨텐츠 거래를 위해 5등급은 고가 컨텐츠 등록시 운영진의 승인을 받아야합니다.     \r\n\r\n최소금액으로 설정하신 후 운영진에게 1:1상담을 통해 해당 컨텐츠의     \r\n\r\n희망 금액과 사유를 적어주시면 확인 후 승인해드리겠습니다.     \r\n');
			return false;
		}
	}
	*/

	if(f.cash.value%10) {
		alert('판매금액은 10캐시 이상, 10캐시 단위로만 입력이 가능합니다.     ');
		f.cash.focus();
		return false;
	}


	//-----------------------------------------
	// 1기가 = 1,073,741,824 bite
	// 20기가 = 1073741824 * 20 = 21474836480
	// 50기가 = 1073741824 * 50 = 53687091200
	//-----------------------------------------
	if(f.size.value > 53687091200) {
		alert('컨텐츠당 최대 50기가까지 업로드가 가능합니다.     \r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.     ');
		return false;
	}

	var mega = Round(f.size.value / 1045576 , 0 ,'') //메가로 변경
	var permWonMin = Math.round(mega/10);
	var permWonMin = Math.round(permWonMin/10)*10;//정수형 첫째자리 처리
	if(permWonMin < 10) var permWonMin = 10;

	var user_id = f.user_id.value;
	if(user_id!='ntrend1' && user_id!='ntrend2' && user_id!='zldnl')
	{	
		if(GetCookie('grade')=='1')
		{
			if(f.cash.value != permWonMin) {
				alert('5등급은 판매금액이 기본포인트로 설정되며 변경할 수 없습니다.     \r\n');
				return false;
			}
		}
		else
		{
			if(f.cash.value < permWonMin) {
				alert('포인트는 파일크기별로 책정되므로, 포인트는 10P 단위로 '+permWonMin+'P 이하로 입력하실 수 없습니다.');
				return false;
			}
		}
	}

	if(msg_length < 20) {
		if(!confirm('등록정보가 부실할 경우 (예:설명 2줄 이하등)     \r\n운영팀으로부터 경고나 제재를 받을수도 있습니다.     \r\n\r\n계속하시겠습니까?')) {
			return false;
		}
	}

    if(!f.code_title.value) {
        f.code_title.value = document.getElementById('code').options[document.getElementById('code').selectedIndex].text;
    }

	f.contents.value=content;		

	if(submitcnt < 1)
	{
		if(!confirm('입력하신 내용을 등록하시겠습니까?     ')) {
			return false;
		}
		else {
			$('uploadBtn').innerHTML='';
			$('divUploadIng').style.display='';
			submitcnt++;
		}
	}
}

// 성인 여가부 권고 배너
function adultbanner(){
	if(document.frm.flag_adult.checked==true){
		document.getElementById('adultBanner').style.display="";
	}else{
		document.getElementById('adultBanner').style.display="none";
	}
}


// 모바일 서비스 허용 체크
function encodeAgree(){
	if(document.frm.mEncoding.checked==true){
		document.getElementById('encodeAgree1').style.display="none";
		document.getElementById('encodeAgree2').style.display="";
		document.frm.agreeEncode.value="Y";
	}else{
		document.getElementById('encodeAgree1').style.display="";
		document.getElementById('encodeAgree2').style.display="none";
		document.frm.agreeEncode.value="";
	}
}


// 대분류 선택
function makeCodeSel(v)
{
	if(v == 'ADT')
	{
		document.frm.flag_adult.checked=true;
		document.frm.flag_adult.disabled=true;
		document.getElementById('adultBanner').style.display="";
	}
	else
	{
		// 게임, 유틸, 문서, 이미지, 교육, 기타 고화질에서 제외
		if(v=='GME' || v=='UTL' || v=='DOC' || v=='IMG' || v=='EDU' || v=='ETC') {
			document.frm.main_where.checked=false;
			document.frm.main_where.disabled=true;
		}
		else {
			document.frm.main_where.checked=false;
			document.frm.main_where.disabled=false;
		}

		document.getElementById('adultBanner').style.display="none";

		document.frm.flag_adult.disabled=false;
		document.frm.flag_adult.checked=false;
	}

	//if(v=='MUS') {
		//alert('* 저작권을 소유하지 않는 국내음원(가요,OST,동요,효과음 등)을     \r\n등록할 경우 제재될 수 있으니 유의해주시기 바랍니다.')
	//}

	sendRequest(returnCodeSel,'&code_cate='+v,'POST','../module/catPrc.php',true,true);
}

function change(add)
{
	sel = document.frm.code;
	for(i=sel.length; i>=0; i--) {
		sel.options[i] = null;
	}
}

function returnCodeSel(oj)
{
	var f = document.frm;
	var res  = decodeURIComponent(oj.responseText);
	var split_data = res.split('^');
	change();//초기화
	for(var i=0; i<split_data.length-1; i++)
	{
		newOption = document.createElement("OPTION");
		var option_key_value = split_data[i].split('|');
		var op_code = option_key_value[0];
		var op_title = option_key_value[1];
		newOption.text = op_title;
		newOption.value = op_code;
		f.code.add(newOption);
	}
	
	f.code.options[0].selected = true;
	f.code_title.value = f.code.options[0].text;
}












// launcher job
function uploadFrmCheckNew(isNew) {

    var f = document.frm;
	var content = myeditor.outputBodyHTML();    

    var filter = /^[a-zA-Z0-9ㄱ-힣\-\ \.\[\]]+$/;			//영문한글숫자 몇개의 특수문자만 허용

    if(isNew == 'Y') {
        var msg_length = myeditor.inputLength();
    } else {
        var msg_length = myeditor.ContentLength();
    }

    if(f.mmsv_upload_list.options.length > 101) {
		alert('컨텐츠의 파일갯수가 너무 많습니다.     \r\n압축 등으로 파일갯수를 50개 이하로 묶어서     \r\n등록해주시기 바랍니다.');
		return false;
	}

	if(f.title.value.length < 4) {
		alert('제목은 4자 이상 입력해주세요!     ');
        f.title.style.backgroundImage='url(none)';
		f.title.focus();
		return false;
	}

    for(var i=0; i < copy_str.length; i++) {
		if(myeditor.outputBodyHTML().indexOf(copy_str[i]) != -1) {
			alert('\r\n             내용에 금지 단어가 포함되어 있습니다.('+copy_str[i]+')  \r\n\r\n※이미지를 스크랩하여 추가 할 경우 등록이 되지 않을 수 있습니다.   ');
			return false;
		}
	}	

    for(var i=0; i < ban_str.length; i++) {
		if(f.title.value.indexOf(ban_str[i]) != -1) {
			alert('제목에 금지 단어가 포함되어 있습니다.('+ban_str[i]+')');
			f.title.focus();
			return false;
		}
	}
	if(!filter.test(f.title.value)) {
		alert('사용가능한 특수문자 . 띄어쓰기 [ ] - 를 입력 해주세요.');
		f.title.focus();
		return false;
	}

	if(!f.mmsv_files.value) {
		alert('파일 또는 폴더를 업로드 해주세요.     ');
		return false;
	}

    //20190125 추가
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'exe' || filechk=='EXE') {
		alert('실행 파일은 업로드 할 수 없습니다.');
		return false;
	}	


	// MP3 파일체크
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'MP3' || filechk=='mp3') {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}	

    var denyFileCnt = 0;
	var chkFiles = f.mmsv_files.value.split('<>');
	for(var i in chkFiles) {
		var chkFile = chkFiles[i].split('||');
		if(chkFile[2].split('.').pop() == 'mp3') {	
			denyFileCnt++;
		}
	}
	if(denyFileCnt > 0) {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}


	if(filechk == 'SCR' || filechk=='scr') {
		alert('SCR 파일은 업로드 할 수 없습니다.');
		return false;
	}

	if(filechk == 'LNK' || filechk=='lnk') {
		alert('LNK 파일은 업로드 할 수 없습니다.');
		return false;
	}

    if(!f.code_cate.value) {
		alert('대분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

	if(!f.code.value) {
		alert('소분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

    // 20180618 파일 여러개일 경우 업로드가 가능하여 위에서 아래방식으로 변경함.
	if( f.code_cate.value == 'PTB' || f.code_cate.value == 'ETC' || f.code_cate.value == 'MOV' || f.code_cate.value == 'DRA' || f.code_cate.value == 'MED' || f.code_cate.value == 'ANI' || f.code_cate.value == 'EDU' || f.code_cate.value == 'ADT' || f.code_cate.value == 'UTL') {
        var denyFileCnt = 0;
        var chkFiles = f.mmsv_files.value.split('<>');
        for(var i in chkFiles) {
            var chkFile = chkFiles[i].split('||');
            if( chkFile[2].split('.').pop() == 'egg' || chkFile[2].split('.').pop() == 'EGG' || chkFile[2].split('.').pop() == 'zip' || chkFile[2].split('.').pop() == 'ZIP' || chkFile[2].split('.').pop() == '7z' || chkFile[2].split('.').pop() == '7Z') {	
                denyFileCnt++;
            }
        }
        if(denyFileCnt > 0) {
            alert('압축 파일은 업로드 할 수 없습니다.');
            return false;
        }
    }

    if(!f.cash.value) {
		alert('판매금액을 입력해주세요.     ');
		f.cash.focus();
		return false;
	}

    if(f.cash.value%10) {
		alert('판매금액은 10캐시 이상, 10캐시 단위로만 입력이 가능합니다.     ');
		f.cash.focus();
		return false;
	}

    //-----------------------------------------
	// 1기가 = 1,073,741,824 bite
	// 20기가 = 1073741824 * 20 = 21474836480
	// 50기가 = 1073741824 * 50 = 53687091200
	//-----------------------------------------
	if(f.size.value > 53687091200) {
		alert('컨텐츠당 최대 50기가까지 업로드가 가능합니다.     \r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.     ');
		return false;
	}

    var mega = Round(f.size.value / 1045576 , 0 ,'') //메가로 변경
	var permWonMin = Math.round(mega/10);
	var permWonMin = Math.round(permWonMin/10)*10;//정수형 첫째자리 처리
	if(permWonMin < 10) var permWonMin = 10;

	var user_id = f.user_id.value;
	if(user_id!='ntrend1' && user_id!='ntrend2' && user_id!='zldnl')
	{	
		if(GetCookie('grade')=='1')
		{
			if(f.cash.value != permWonMin) {
				alert('5등급은 판매금액이 기본포인트로 설정되며 변경할 수 없습니다.     \r\n');
				return false;
			}
		}
		else
		{
			if(f.cash.value < permWonMin) {
				alert('포인트는 파일크기별로 책정되므로, 포인트는 10P 단위로 '+permWonMin+'P 이하로 입력하실 수 없습니다.');
				return false;
			}
		}
	}

	if(msg_length < 20) {
		if(!confirm('등록정보가 부실할 경우 (예:설명 2줄 이하등)     \r\n운영팀으로부터 경고나 제재를 받을수도 있습니다.     \r\n\r\n계속하시겠습니까?')) {
			return false;
		}
	}

    if(!f.code_title.value) {
        f.code_title.value = document.getElementById('code').options[document.getElementById('code').selectedIndex].text;
    }

	f.contents.value=content;		    

    if(submitcnt < 1)
	{
		if(!confirm('입력하신 내용을 등록하시겠습니까?     ')) {
			return false;
		}
		else {
            document.getElementById('uploadBtn').innerHTML = '';
            document.getElementById('divUploadIng').style.display = '';
			submitcnt++;
		}
	}
}


function cb_file_succ(data){    
    // console.log('cb_succ ' + data.type);    
}
function cb_file_fail(data){
    // console.log('cb_fail ' + data.type);
}

function cb_files_json(data){
    if( !data ) {
        return false;
    }
    if (data.indexOf('^^') == -1){ //folder
        // console.log('cb_files_json folder ==>' + data);
        var filelist = data.split("<>");
        var newArr = new Array(filelist.length);
        for (i = 0; i < filelist.length ; i++){
            var file = filelist[i].split("||");    
            newArr[i] = file;            
        }               
        
        for(k = 0 ; k < newArr.length ; k++) {
            UpSelectCompleteNew(trim(newArr[k][2]), newArr[k][1], newArr[k][0]); // 기존함수            
        }
        mmsv_Upload_Insert_New('folder');
    } else {  //file
        // console.log('cb_files_json file ==>' + data);
        ReturnFileDataOther(data); // 기존함수
    }
}
function ReturnFileDataOther(v) {    
    if (v) {
		var fileUrlArray = v.split("||");
        var of = document[Name_Insert_Form];   
		var arr_files_list = new Array();
		var plus_size = parseInt('0');

		of.filetype.value = 'file';
		of.filepath.value = '';

		for (var h=0;h < fileUrlArray.length; h++ ) {
			var TmpArray	= fileUrlArray[h].split("^^");
			var TmpFileSize = TmpArray[1];

			of.filepath.value = TmpArray[0];
			plus_size += parseInt(TmpArray[1]);
            			
			arr_files_list[h] = "-1||"+TmpArray[1]+"||"+TmpArray[0];
		}

		if(h==1) {
			var sp_filename = arr_files_list[0].split('\\');
        } else {
			var sp_filename = arr_files_list[1].split('\\');
        }

		of.filename.value = sp_filename[sp_filename.length-1];
		//of.filepath.style.backgroundImage='url(none)';

		of.mmsv_files.value = "";
		of.mmsv_files.value = arr_files_list.join("<>");

		of.size.value = plus_size;

		var mega = Round(of.size.value / 1045576 , 0 ,'')	//메가로 변경
		var permWonMin = Math.round(mega/10);
		var permWonMin = Math.round(permWonMin/10)*10;		//정수형 첫째자리 처리
		if(permWonMin < 10) 
			var permWonMin = 10;	
		
		of.cash.value = permWonMin;

		document.getElementById('printSize').innerHTML = parseSize(of.size.value,2);
		
		if(plus_size > 53687091200){
			alert('컨텐츠당 최대 50기가까지 업로드가 가능합니다.     \r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.      ');
		}
    }
}
// launcher job

// launcher job renew
function uploadFrmCheckReNew() {

    var f = document.frm;
	var content = myeditor.outputBodyHTML();    

    var filter = /^[a-zA-Z0-9ㄱ-힣\-\ \.\[\]]+$/;			//영문한글숫자 몇개의 특수문자만 허용    
    var msg_length = myeditor.inputLength();    

    if(f.mmsv_upload_list.options.length > 101) {
		alert('컨텐츠의 파일갯수가 너무 많습니다.     \r\n압축 등으로 파일갯수를 50개 이하로 묶어서     \r\n등록해주시기 바랍니다.');
		return false;
	}

	if(f.title.value.length < 4) {
		alert('제목은 4자 이상 입력해주세요!     ');        
		f.title.focus();
		return false;
	}

    for(var i=0; i < copy_str.length; i++) {
		if(myeditor.outputBodyHTML().indexOf(copy_str[i]) != -1) {
			alert('\r\n             내용에 금지 단어가 포함되어 있습니다.('+copy_str[i]+')  \r\n\r\n※이미지를 스크랩하여 추가 할 경우 등록이 되지 않을 수 있습니다.   ');
			return false;
		}
	}	

    for(var i=0; i < ban_str.length; i++) {
		if(f.title.value.indexOf(ban_str[i]) != -1) {
			alert('제목에 금지 단어가 포함되어 있습니다.('+ban_str[i]+')');
			f.title.focus();
			return false;
		}
	}
	if(!filter.test(f.title.value)) {
		alert('사용가능한 특수문자 . 띄어쓰기 [ ] - 를 입력 해주세요.');
		f.title.focus();
		return false;
	}

	if(!f.mmsv_files.value) {
		alert('파일 또는 폴더를 업로드 해주세요.     ');
		return false;
	}

    //20190125 추가
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'exe' || filechk=='EXE') {
		alert('실행 파일은 업로드 할 수 없습니다.');
		return false;
	}	


	// MP3 파일체크
    var filechk = f.mmsv_files.value.substr(f.mmsv_files.value.length-3,3);
	if(filechk == 'MP3' || filechk=='mp3') {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}	

    var denyFileCnt = 0;
	var chkFiles = f.mmsv_files.value.split('<>');
	for(var i in chkFiles) {
		var chkFile = chkFiles[i].split('||');
		if(chkFile[2].split('.').pop() == 'mp3') {	
			denyFileCnt++;
		}
	}
	if(denyFileCnt > 0) {
		alert('MP3 파일은 업로드 할 수 없습니다.');
		return false;
	}


	if(filechk == 'SCR' || filechk=='scr') {
		alert('SCR 파일은 업로드 할 수 없습니다.');
		return false;
	}

	if(filechk == 'LNK' || filechk=='lnk') {
		alert('LNK 파일은 업로드 할 수 없습니다.');
		return false;
	}

    if(!f.code_cate.value) {
		alert('대분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

	if(!f.code.value) {
		alert('소분류를 선택해주세요.     ');
		f.code_cate.focus();
		return false;
	}

    // 20180618 파일 여러개일 경우 업로드가 가능하여 위에서 아래방식으로 변경함.
	if( f.code_cate.value == 'PTB' || f.code_cate.value == 'ETC' || f.code_cate.value == 'MOV' || f.code_cate.value == 'DRA' || f.code_cate.value == 'MED' || f.code_cate.value == 'ANI' || f.code_cate.value == 'EDU' || f.code_cate.value == 'ADT' || f.code_cate.value == 'UTL') {
        var denyFileCnt = 0;
        var chkFiles = f.mmsv_files.value.split('<>');
        for(var i in chkFiles) {
            var chkFile = chkFiles[i].split('||');
            if( chkFile[2].split('.').pop() == 'egg' || chkFile[2].split('.').pop() == 'EGG' || chkFile[2].split('.').pop() == 'zip' || chkFile[2].split('.').pop() == 'ZIP' || chkFile[2].split('.').pop() == '7z' || chkFile[2].split('.').pop() == '7Z') {	
                denyFileCnt++;
            }
        }
        if(denyFileCnt > 0) {
            alert('압축 파일은 업로드 할 수 없습니다.');
            return false;
        }
    }

    if(!f.cash.value) {
		alert('판매금액을 입력해주세요.     ');
		f.cash.focus();
		return false;
	}

    if(f.cash.value%10) {
		alert('판매금액은 10캐시 이상, 10캐시 단위로만 입력이 가능합니다.     ');
		f.cash.focus();
		return false;
	}

    //-----------------------------------------
	// 1기가 = 1,073,741,824 bite
	// 20기가 = 1073741824 * 20 = 21474836480
	// 50기가 = 1073741824 * 50 = 53687091200
	//-----------------------------------------
	if(f.size.value > 53687091200) {
		alert('컨텐츠당 최대 50기가까지 업로드가 가능합니다.     \r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.     ');
		return false;
	}

    var mega = Round(f.size.value / 1045576 , 0 ,'') //메가로 변경
	var permWonMin = Math.round(mega/10);
	var permWonMin = Math.round(permWonMin/10)*10;//정수형 첫째자리 처리
	if(permWonMin < 10) var permWonMin = 10;

	var user_id = f.user_id.value;
	if(user_id!='ntrend1' && user_id!='ntrend2' && user_id!='zldnl')
	{	
		if(GetCookie('grade')=='1')
		{
			if(f.cash.value != permWonMin) {
				alert('5등급은 판매금액이 기본포인트로 설정되며 변경할 수 없습니다.     \r\n');
				return false;
			}
		}
		else
		{
			if(f.cash.value < permWonMin) {
				alert('포인트는 파일크기별로 책정되므로, 포인트는 10P 단위로 '+permWonMin+'P 이하로 입력하실 수 없습니다.');
				return false;
			}
		}
	}

	if(msg_length < 20) {
		if(!confirm('등록정보가 부실할 경우 (예:설명 2줄 이하등)     \r\n운영팀으로부터 경고나 제재를 받을수도 있습니다.     \r\n\r\n계속하시겠습니까?')) {
			return false;
		}
	}

    if(!f.code_title.value) {
        f.code_title.value = document.getElementById('code').options[document.getElementById('code').selectedIndex].text;
    }

    var itemColorVal = f.item_color.value;
    var itemBoldVal = f.item_bold.value;
    var optionTitle = "|" + itemColorVal + "||" + itemBoldVal + "||";
    f.option_title.value = optionTitle;

	f.contents.value=content;		    

    if(submitcnt < 1)
	{
		if(!confirm('입력하신 내용을 등록하시겠습니까?     ')) {
			return false;
		}
		else {            
			submitcnt++;
		}
	}
}

function cb_files_json_renew(data){
    if( !data ) {
        return false;
    }
    if (data.indexOf('^^') == -1){ //folder
        // console.log('cb_files_json folder ==>' + data);
        var filelist = data.split("<>");
        var newArr = new Array(filelist.length);
        for (i = 0; i < filelist.length ; i++){
            var file = filelist[i].split("||");    
            newArr[i] = file;            
        }               
        
        for(k = 0 ; k < newArr.length ; k++) {
            UpSelectCompleteReNew(trim(newArr[k][2]), newArr[k][1], newArr[k][0]); // 기존함수            
        }
        mmsv_Upload_Insert_ReNew('folder');
    } else {  //file
        // console.log('cb_files_json file ==>' + data);
        ReturnFileDataOther_renew(data); // 기존함수
    }
}
function ReturnFileDataOther_renew(v) {    
    if (v) {
		var fileUrlArray = v.split("||");
        var of = document[Name_Insert_Form];   
		var arr_files_list = new Array();
		var plus_size = parseInt('0');

		of.filetype.value = 'file';
		of.filepath.value = '';

		for (var h=0;h < fileUrlArray.length; h++ ) {
			var TmpArray	= fileUrlArray[h].split("^^");
			var TmpFileSize = TmpArray[1];

			of.filepath.value = TmpArray[0];
			plus_size += parseInt(TmpArray[1]);
            			
			arr_files_list[h] = "-1||"+TmpArray[1]+"||"+TmpArray[0];
		}

		if(h==1) {
			var sp_filename = arr_files_list[0].split('\\');
        } else {
			var sp_filename = arr_files_list[1].split('\\');
        }

		of.filename.value = sp_filename[sp_filename.length-1];

		of.mmsv_files.value = "";
		of.mmsv_files.value = arr_files_list.join("<>");

		of.size.value = plus_size;

		var mega = Round(of.size.value / 1045576 , 0 ,'')	//메가로 변경
		var permWonMin = Math.round(mega/10);
		var permWonMin = Math.round(permWonMin/10)*10;		//정수형 첫째자리 처리
		if(permWonMin < 10) 
			var permWonMin = 10;	
		
		of.cash.value = permWonMin;

        document.getElementById('file_folder_list').innerHTML = "<div>" + sp_filename[sp_filename.length-1] + "</div>";
		document.getElementById('printSize').innerHTML = parseSize(of.size.value,2);
		
		if(plus_size > 53687091200){
			alert('컨텐츠당 최대 50기가까지 업로드가 가능합니다.     \r\n\r\n용량이 클 경우 분할해서 등록해주시기 바랍니다.      ');
		}
    }
}
// launcher job renew