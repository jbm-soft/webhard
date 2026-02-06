document.write("<div id='nick_info' style='display:none;position:absolute;'></div>");
document.write("<div id='logInfo' style='visibility:hidden;display:none;border:0;width:0;height:0;'></div>");

// 금지어 셋팅하삼
var noUsingStr = new Array('새끼','개새끼','소새끼','병신','지랄','씨팔','십팔','니기미','찌랄','지랄','쌍년','쌍놈','빙신','좆까','니기미','좆같은게','잡놈','벼엉신','바보새끼','씹새끼','씨발','씨바','씨팔','시벌','씨벌','떠그랄','좆밥','쉐이','등신','미친놈','미친넘','찌랄','죽습니다','씨밸넘','사기','노모','야동','강간','filenori','파일노리','파일 노리','mypot','마이팟');

var _USE_;			//특정 스크립트를 구분해서 쓴다

// 브라우저를 확인
var n4 = (document.layers)?true:false; 
var e4 = (document.all)?true:false;
//////////////////////////////////////////////////

function hidestatus() {
	window.status=''
	return true;
}

function returnEventFalse(){
	event.returnValue = false;
}

if(_USE_!=1)
{
	if (document.layers)
		document.captureEvents(Event.MOUSEOVER | Event.MOUSEOUT)
		document.onmouseover=hidestatus;
		document.onmouseout=hidestatus;
}


// element 처리 함수
function $(getid) {
	return document.getElementById(getid);
}

// 배열에 값이 있는지 검사
function in_array(Val,Arr)
{
	for(var i=0; i<Arr.length; i++) {
		if(Val == Arr[i]) {
			return true;
			break;
		}
	}
}

function array_search(str,arr)
{
	for(var i=0; i<arr.length; i++)
	{
		if(str == arr[i]) {
			return i;
			break;
		}
	}
}

// 라디오 , 체크박스 checked
function checked_input(input_name,input_value)
{
	for(i=0; i<document.forms.length; i++)
	{
		for(j=0; j<document.forms[i].elements.length; j++) {
			with(document.forms[i].elements[j]) {
				if(name == input_name) {
					if( value == input_value ) { checked = true; }
					else if(type!='radio' && type != 'checkbox') { value = input_value; }
				}
			}
		}
	}
}

function setCookie( name, value, expiredays)
{
	var todayDate = new Date();
	todayDate.setDate( todayDate.getDate() + expiredays);
	document.cookie = name + '=' + escape( value ) + '; path=/;'
}

// 체크했는지 확인
function chkRadio(input)
{
	var rd_cnt=input.length;
	var chk=false;
	for(i=0;i<rd_cnt;i++){
		if(input[i].checked){
			chk=true;
			break; 
		}
	}
	if(!chk){
		return false;
	}
		return true; 
}

// 새창
function openWin(url, target, w, h, s) {
	var winleft = (screen.width - w) / 2;
	var wintop = (screen.height - h) / 2 -35;
    var its = window.open(url,target,'width='+w+',height='+h+',top='+wintop+',left='+winleft+', scrollbars='+s); 
    its.focus();
}

//새창2
function openWin2(url, target, w, h, s) {
	var winleft = (screen.width - w) / 2;
	var wintop = (screen.height - h) / 2 -35;
    var its = window.open(url,target,'width='+w+',height='+h+',top='+wintop+',left='+winleft+', resizable=no,status=no ,scrollbars='+s); 
    its.focus();
}

function openWindow(url, target, l, t, w, h, s) {
    var its = window.open(url,target,'width='+w+',height='+h+',top='+t+',left='+l+', scrollbars='+s); 
    its.focus();
}

//셀렉트 박스 option 넣기
function optionAdd(input_name, text , value){
	newOption = document.createElement("OPTION"); 
	newOption.text = text; 
	newOption.value = value; 
	input_name.add(newOption); 
}

//셀렉트 박스 selected
function setSelect(obj,value){
    if(value){
      var str = "document.all['"+obj+"'].value = '"+value+"';";
      eval(str);	 
    }
}



// 쿠키가져오기
function GetCookie(name) 
{
    var result = null;
    var myCookie = " " + document.cookie + ";";
    var searchName = " " + name + "=";
    var startOfCookie = myCookie.indexOf(searchName);
    var endOfCookie;
    if (startOfCookie != -1) 
    {
        startOfCookie += searchName.length; 
        endOfCookie = myCookie.indexOf(";", startOfCookie);
        result = unescape(myCookie.substring(startOfCookie, endOfCookie));
    }
    return result;
}

//이미지 팝업
function popimg(img){
	img1= new Image(); 
	img1.src=(img); 
	imgControll(img); 
	return;
} 

function imgControll(img){ 
	if((img1.width!=0)&&(img1.height!=0)){ 
		viewImage(img); 
	} 
	else{ 
		controller="imgControll('"+img+"')"; 
		intervalID=setTimeout(controller,20); 
	} 
} 

function viewImage(img){ 
	W=img1.width+17; 
	H=img1.height; 
	O="width="+W+",height="+H+",scrollbars=yes"; 
	imgWin=window.open("","",O); 
	imgWin.document.write("<html><head><title>이미지 미리보기</title></head>");
	imgWin.document.write("<body topmargin=0 leftmargin=0>");
	imgWin.document.write("<img src="+img+" onclick='self.close()' style=cursor:hand>");
	imgWin.document.close();
}

//숫자만
function isNum(e){ 
	if ((event.keyCode >= 45 && event.keyCode <= 57) || (event.keyCode >= 96 && event.keyCode <= 105) || event.keyCode == 8|| event.keyCode==13 || event.keyCode==9) return true;
	else return false; 
}


//로긴폼체크
function frmCheck(){
	var frm = document.loginFrm;
	if(!frm.mb_id.value){
		alert('아이디가 입력되지 않았습니다.      \n');
		frm.mb_id.focus();
		return false;
	}
	if(!frm.mb_pw.value){
		alert('비밀번호가 입력되지 않았습니다.      \n');
		frm.mb_pw.focus();
		return false;
	}
	ajaSubmit();
}

//팝업로긴폼체크
function frmCheck_pop(){
	var frm = document.loginFrm;
	if(!frm.mb_id.value){
		alert('아이디가 입력되지 않았습니다.      \n');
		frm.mb_id.focus();
		return false;
	}
	if(!frm.mb_pw.value){
		alert('비밀번호가 입력되지 않았습니다.      \n');
		frm.mb_pw.focus();
		return false;
	}
	ajaSubmit_pop();
}

function onloadMenuDisplay(){
	if(GetCookie('mid')){
		$('purchase_list').style.display='block';
		if(GetCookie('grade')) $('regist_list').style.display='block';
	}
}


//로그인
function ajaSubmit(){
	var frm = document.loginFrm;
	var valId = frm.mb_id.value;
	var valPw = frm.mb_pw.value;
	if(frm.log_save.checked==true){
		var log_save = frm.log_save.value;
	}else{
		var log_save = '';
	}
	frm.mb_id.disabled=true;
	frm.mb_pw.disabled=true;	
	sendRequest(idCheck,'&act=ok&mb_id='+valId+'&mb_pw='+valPw+'&log_save='+log_save,'POST','./module/loginPrc.php',true,true);
}


//팝업 로그인
function ajaSubmit_pop(){
	var frm = document.loginFrm;
	var valId = frm.mb_id.value;
	var valPw = frm.mb_pw.value;
	var validx = frm.idx.value;	
	var div = frm.div.value;	
	var cash = frm.cash.value;	
	var adult = frm.adult.value;	
	if(frm.log_save.checked==true){
		var log_save = frm.log_save.value;
	}else{
		var log_save = '';
	}
	frm.mb_id.disabled=true;
	frm.mb_pw.disabled=true;	sendRequest(idCheck,'&act=pop_ok&mb_id='+valId+'&mb_pw='+valPw+'&log_save='+log_save+'&validx='+validx+'&div='+div+'&cash='+cash+'&adult='+adult ,'POST','/main/module/loginPrc.php',true,true);
}

//로그인 결과처리
function idCheck(oj){
	var frm = document.loginFrm;
	var res  = decodeURIComponent(oj.responseText);

	var split_res = res.split('|');	
	switch(split_res[0]){
		case 'noid':
			var text = '일치하는 아이디가 없습니다.';
			alert(text);
			frm.mb_id.disabled=false;
			frm.mb_pw.disabled=false;
			break;
		case 'nopass' :
			var text = '패스워드가 일치하지 않습니다.';
			alert(text);
			frm.mb_id.disabled=false;
			frm.mb_pw.disabled=false;
			break;
		case 'limit_site' :
			if(split_res[1]!=0 && split_res[2]!=0){
				var text = '회원님은 제재로 인해 아래기간동안 파일조를 이용할 수 없습니다.     \r\n\r\n- 제재사유 : '+split_res[3]+'     \r\n\r\n- 제재기간 : '+split_res[1]+'부터 '+split_res[2]+'까지    ';
				alert(text);
				frm.mb_id.disabled=false;
				frm.mb_pw.disabled=false;
			}else{
				var text = '회원님의 계정은 제재로 인해 삭제되었습니다.      \r\n\r\n- 제재사유 : '+split_res[3];
				alert(text);
				frm.mb_id.disabled=false;
				frm.mb_pw.disabled=false;
			}
			break;	
		case 'logok_pop' :	
			parent.opener.opener. location.reload();
			parent.opener.location.href='http://www.filejo.com/main/popup/bbs_info.php?idx='+split_res[1];			
			freeDonwload_pop(split_res[1],split_res[2]);			
			break;
		
		case 'logok_popD' :		
			parent.opener.opener. location.reload();
			parent.opener.location.href='http://www.filejo.com/main/popup/bbs_info.php?idx='+split_res[1];	
			contentsDownload(split_res[1],split_res[3],split_res[4],split_res[5]);				
			break;

		case 'logok_popC' :
			parent.opener.opener. location.reload();
			parent.opener.location.href='http://www.filejo.com/main/popup/bbs_info.php?idx='+split_res[1];			
			downTryCoupon(split_res[1],split_res[3],split_res[4],split_res[5]);			
			break;

		case 'logok' :
			sendRequest(resultValue,'','get','./module/login_ok.php',true,true);
			$('logInfo').innerHTML = 'isLogin';
			if(location.href.indexOf('storage.php')!=-1) onloadMenuDisplay();		//파일조 메뉴일때
			if(location.href.indexOf('bbs.php')!=-1) location.reload();		//게시판일때 리프레쉬
			//if(GetCookie('memo_cnt')>0) openWin('./popup/check_memo.php','new','360','190','no'); //새쪽지팝업
		
	}
}

//결과 뿌려주기
function resultValue(oj){
	var res  = decodeURIComponent(oj.responseText);
	$('loginBox').innerHTML = res;
}

//엔터서브밋
function onkeyUpFunc(){
var keyValue = event.keyCode;
	if ( keyValue==13 ) {
		frmCheck();
	}else{
		return;
	}
}

//팝업 로긴 엔터서브밋
function onkeyUpFunc_pop(){
var keyValue = event.keyCode;
	if ( keyValue==13 ) {
		frmCheck_pop();
	}else{
		return;
	}
}

function onkeyUpChk(funct){
	var keyValue = event.keyCode;
	if ( keyValue==13 ) {
		var funcObj = eval(funct);
		funcObj();
		return false;
	}else{
		return;
	}
}


function searchFrmChk(){

	var frm = document.searchFrm;
	var searchString = frm.search.value;
	var realStr = searchString.replace(/\s/gi, "");

	if(frm.search_type.value==''){
		alert('검색분류를 선택해주세요.     ');
		frm.search_type.focus();
		return false;
	}

	
	if(searchString.length < 2){
		alert('검색어는 2자이상 입력하셔야 합니다.     ');
		frm.search.value='';
		frm.search.focus();
		return false;
	}

	if(realStr.length < 2){
		alert('공백을 제거한 검색어는 2자 이상 입력하셔야 합니다.     ');
		frm.search.value='';
		frm.search.focus();
		return false;
	}

	var splitSearchString = searchString.split(' ');
	if(splitSearchString.length > 4){
		alert('띄어쓰기는 3번 이하로 입력해주십시요.');
		return false;
	}


	sendRequest(returnSearchFrmChk,'&act=ok&type=0&str='+searchString,'POST','./module/searchChk.php',true,true);
}


function returnSearchFrmChk(oj){
	var res  = decodeURIComponent(oj.responseText);
	var frm = document.searchFrm;

	if(res=='maxprc'){
		alert('현재 사용자가 많아 검색이 지연되고 있습니다     \r\n잠시후에 다시 이용해주시기 바랍니다.     \r\n');
		return false;
	}else if(res=='ok'){
		frm.submit();
	}else{
		alert('해당 검색어로 검색하실 수 없습니다.     \r\n');
		return false;
	}
}


//반올림
function Round(Num, Position , Base)
{
	if(Position == 0) return Math.round(Num); 
	else if(Position > 0)
	{
		var cipher = '1';
		for(var i=0; i < Position; i++ ) cipher = cipher + '0';
		var no = Number(cipher);
		if(Base=="F") return Math.round(Num * no) / no;
		else return Math.round(Num / no) * no;		
	}
}

//용량계산
function parseSize(val,Position){
	var size = parseInt(val);
	if(size==0) return "0Bytes";
	if(size < 1024) return size + "Bytes";
	else if (size < Math.pow(1024,2)) return Round(size /  1024,Position,'F') + "KB";
	else if (size < Math.pow(1024,3)) return Round(size /  (1024*1024),Position,'F') + "MB";
	else if (size < Math.pow(1024,4)) return Round(size /  (1024*1024*1000),Position,'F') + "GB";
	else return Round(size /  Math.pow(1024,4),Position,'F') + "TB";	
}


function number_format(num){
	var num_str = num.toString()
	var result = ''

	for(var i = 0; i<num_str.length; i++)
	{
	  var tmp = num_str.length-(i+1)
	  if(i%3==0 && i!=0) result = ',' + result
	  result = num_str.charAt(tmp) + result
	}

	return result;
}

//인풋박스 배경컨트롤
function bgControl(obj,img){
	if(obj.value){
		obj.style.backgroundImage='url(none)';
	}else{
		obj.style.backgroundImage="url("+img+")";
	}
}

function bgControl_imsi(obj,img){
	if(obj.value){
		obj.style.backgroundImage='url(none)';
	}else{
		obj.style.backgroundImage="url("+img+")";
	}
}


//인풋박스 배경컨트롤
function bgControl2(obj,img){
	var obj2 = document.getElementById(obj);
	if(obj2.value){
		obj2.style.backgroundImage='url(none)';
	}else{
		obj2.style.backgroundImage="url("+img+")";
	}
}

function getTimestamp(){
	var nowTime = new Date().getTime();
	var strNowTime = new String(nowTime);
	var nowTimeStamp = parseInt(strNowTime.substring(0,10));
	return nowTimeStamp;
}

//로그인 체크 이동
function a_href(url){
	if(GetCookie('mid')){
		var nowTimestamp = getTimestamp();
		var minimumTime = "1763870710";
		var maximumTime = "1764043510";

		if(nowTimestamp > minimumTime && nowTimestamp < maximumTime){
			self.location.href=url;
		}else{
			alert('"사용하시는 컴퓨터의 시간이 맞지 않습니다."      \r\n\r\n컴퓨터의 시간이 맞지 않을 경우 사이트 이용에     \r\n불편함이 있을 수 있으므로 오른쪽 하단의 시계를      \r\n더블클릭하여 정확한 날짜와 시간을 맞추어주시기 바랍니다.     ');
			location.href='http://filejo.com';
			return;
		}
	}else{
		alert('로그인 후 이용해주세요!    ');
	}
}


function a_href_19(url,target){
	if(GetCookie('mid')){
		if(GetCookie('adult')!='1'){
			alert('성인인증 후 이용하실 수 있습니다.     ');
			openWin('/main/popup/adult.php', 'adultCheck', '330','230', 'no');
		}else{
			if(target) var targeting = eval(target); else var targeting = eval('self');
			targeting.location.href=url;
		}
	}else{
		alert('로그인 후 이용하실 수 있습니다.     ');
	}
}

//XP 팝업 사이즈조절 - phpschool 시니컬한체리필터
function winResize(width,height){
	if(!width) var Dwidth = parseInt(document.body.scrollWidth); 
	if(!height) var Dheight = parseInt(document.body.scrollHeight);

	var divEl = document.createElement("div"); 
	divEl.style.position = "absolute"; 
	divEl.style.left = "0px"; 
	divEl.style.top = "0px"; 
	divEl.style.width = "100%"; 
	divEl.style.height = "100%"; 

	document.body.appendChild(divEl); 

	window.resizeBy(Dwidth-divEl.offsetWidth, Dheight-divEl.offsetHeight); 
	document.body.removeChild(divEl); 
}

function winResize1(width,height){
	if(!width) var Dwidth = parseInt(document.body.scrollWidth); 
	if(!height) var Dheight = parseInt(document.body.scrollHeight);

	var divEl = document.createElement("div"); 
	divEl.style.position = "absolute"; 
	divEl.style.left = "0px"; 
	divEl.style.top = "0px"; 
	divEl.style.width = "100%"; 
	divEl.style.height = "100%"; 

	document.body.appendChild(divEl); 

	var openHeight = window.screen.height;	
	window.resizeBy(Dwidth-divEl.offsetWidth, openHeight); 
	document.body.removeChild(divEl); 
}


function a_href_mypage(url){
	if(GetCookie('grade')){
		self.location.href=url+'?doc=seller_index';
	}else{
		a_href(url+'?doc=index');
	}
}

function seller_href(url){
	if(GetCookie('grade') > 0){
		self.location.href=url;
	}else{
		alert('해당 메뉴는 판매자 신청 후 이용하실 수 있습니다.     ');
	}
}


function moveFileBoxNick(v){
	var blogWin = window.open('/blog/index.html?blog='+v,'targetBlog','width=1017 , height=650 , top=10 , left=10 , status=no , scrollbars=yes');
}

function openFilebox(v){
	var fileBox = window.open('/blog/index.php?blog='+v,'targetBlog','width=1017 , height=650 , top=10 , left=10 , status=no , scrollbars=yes');
	fileBox.focus();
}

function reqFilebox(v){
	var fileBox = window.open('/blog/make.php?blog='+v,'targetBlog','width=1017 , height=650 , top=10 , left=10 , status=no , scrollbars=yes');
	fileBox.focus();
}

//다중 체크박스
function ajaxSend(obj , acturl , act , func , msgTrue , msgFalse){		//ajaxSend("체크박스이름 예)check[]" , "ajax통신할 url 예)./multy_result.php" ,"act값" , "리턴받을 함수명 예)fn1")
	var frmValue ='';
	var j=0;
	if(obj==null){														//체크박스 없을때

	}else if(obj.value==undefined){								//체크박스가 2개이상
		for(var i=0;i<obj.length;i++ ){
			if(obj[i].checked==true){
					var use = 'ok';
			}
		}
		if(use=='ok'){
			if(confirm(msgTrue)){
				for(var i=0;i<obj.length;i++ ){
					if(obj[i].checked==true){
						frmValue += '&act='+act+'&chkvalue['+j+']='+obj[i].value;
						j = j+1;
					}
				}
				sendRequest(eval(func),frmValue,'POST',acturl,true,true);
			}
		}else{
			alert(msgFalse);
			return false;
		}
	}else{																	//체크박스 하나일때
		if(obj.checked==true){
			if(confirm(msgTrue)){
				frmValue= '&act='+act+'&chkvalue[0]='+obj.value;
				sendRequest(eval(func),frmValue,'POST',acturl,true,true);
			}
		}else{
			alert(msgFalse);
			return false;
		}
	}
}

function popSend(obj , acturl ,space,msgTrue,msgFalse,w,h,top,s){		//top은 + 또는 -가능
	if(document.getElementById(space)==null){ alert('객체를 찾을수 없습니다.'); return false;}
	var width = screen.width;var height=screen.height;
	var winwidth = w/2;var winheight = w/2;
	var width = (screen.width/2) -winwidth;
	var height = (screen.height/2) -winheight+top;

	if(obj==null){														//체크박스 없을때

	}else if(obj.value==undefined){								//체크박스가 2개이상
		for(var i=0;i<obj.length;i++ ){
			if(obj[i].checked==true){
					var use = 'ok';
			}
		}
		if(use=='ok'){
			if(confirm(msgTrue)){
				var frmValue = '';
				frmValue += "<form name='f' method='post' width='0' height='0'>";
				var j=0;
				for(var i=0;i<obj.length;i++ ){
					if(obj[i].checked==true){
						frmValue += "<input type=hidden name=inputVal["+j+"] value="+obj[i].value+">";
						j=j+1;
					}
				}
				frmValue += "</form>";
				document.getElementById(eval("space")).innerHTML = frmValue;
				window.open('','opentarget','width='+w+' , height='+h+' , left='+width+' , top='+height+' , scrollbars='+s);
				document.f.target='opentarget';
				document.f.action=acturl;
				document.f.submit();
			}
		}else{
			alert(msgFalse);
			return false;
		}
	}else{																	//체크박스 하나일때
		if(obj.checked==true){
			var j=0;
			if(confirm(msgTrue)){
				var frmValue = '';
				frmValue += "<form name='f' method='post' width='0' height='0'>";
				frmValue += "<input type=hidden name=inputVal["+j+"] value="+obj.value+">";
				frmValue += "</form>";

				document.getElementById(eval("space")).innerHTML = frmValue;
				window.open('','opentarget','width='+w+' , height='+h+' , left='+width+' , top='+height);
				document.f.target='opentarget';
				document.f.action=acturl;
				document.f.submit();
			}
		}else{
			alert(msgFalse);
			return false;
		}
	}
}

function chkAll(obj){
	if(obj==null){														//체크박스 없을때
	}else if(obj.value==undefined){								//체크박스가 2개이상
		for(var i=0;i<obj.length;i++ ){
			obj[i].checked=true;
		}
	}else{																	//체크박스 하나일때
		obj.checked=true;
	}
}

function unChkAll(obj){
	if(obj==null){														//체크박스 없을때
	}else if(obj.value==undefined){								//체크박스가 2개이상
		for(var i=0;i<obj.length;i++ ){
			obj[i].checked=false;
		}
	}else{																	//체크박스 하나일때
		obj.checked=false;
	}
}

// HTML 특수문자를 변환
String.prototype.htmlChars = function () {
var str = ((this.replace('"', '&amp;')).replace('"', '&quot;')).replace('\'', '&#39;');
return (str.replace('<', '&lt;')).replace('>', '&gt;');
}

// 좌우 공백없애는 함수
String.prototype.trim = function () { return this.replace(/(^\s*)|(s*$)/g, ""); }

// 왼쪽 공백없애는 함수
String.prototype.ltrim = function () { return this.replace(/^\s*/g, ""); }

// 오른쪽 공백없애는 함수
String.prototype.rtrim = function () { return this.replace(/s*$/g, ""); }


// 이동할 url , 파라미터 문자열 
// param 형식 ex) <input type='hidden' name='A' value='B'><input type='hidden' name='A' value='D'>
// param = "A=B&C=D"
 function makeForm(url, target , param) {
	var text = "";
	var temp = "";
	var i = 0;
	var j = 0;
	text = "<form name='PageForm' method='post' action='"+ url +"' target='"+ target +"'>";
	var strPart = param.split("^");  
	
	for(i=0; i < strPart.length; i++) {
		var strPart2 = strPart[i].split("〓");
		for(j=0; j < strPart2.length; j++) {
			if( j%2==0) {
				temp += "<input type='hidden' name='"+ strPart2[j] +"'";
			} else {
				temp += " value='"+ strPart2[j] +"'>";
			}
		}
	}
	text += temp;
	text += "</form>"
	document.all.logInfo.innerHTML = text;
	document.PageForm.submit();
}

function ktfUrl(){
	if(!GetCookie('mid')){
		alert('로그인 후 이용해주십시요.     ');
		return false;
	}
	sendRequest(returnKtfUrl,'&act=ok','POST','./module/ktfUrl.php',true,true);
}


function returnKtfUrl(oj){
	var res  = decodeURIComponent(oj.responseText);
	if(res=='nologin'){
		return;
	}
	window.open(res,'ktfAd','');
	if($('ktf')){
		$('ktf').style.display='none';
	}
}



function adUrl(idx){
	if(!GetCookie('mid')){
		alert('로그인 후 이용해주십시요.     ');
		return false;
	}
	sendRequest(returnAdUrl,'&act=ok&idx='+idx,'POST','./module/adUrl.php',true,true);
}

function returnAdUrl(oj){
	var res  = decodeURIComponent(oj.responseText);
	if(res=='nologin'){
		return;
	}
	if(adLinkIdx=='4' || adLinkIdx=='5' || adLinkIdx=='13' ){
		location.href=res;
	}else{
		window.open(res,'ad_main','');
	}
	//메인 베너를 클릭했을때 베너를 보이지 않게
	if($('adBody')){
		$('adBody').style.display='none';
	}
}

function chkDownApp(idx,cash,adult,div){
	if(!GetCookie('mid')){		
		window.open("../popup/login_pop.php?idx="+idx+"&cash="+cash+"&adult="+adult+"&div="+div,"login_pop","width=400,height=300,top=300,left=500,scrolling=no");
		return false;
	}
	try{	
		WebCtrl.CheckInstall();
		return true;
	}catch(e){
		openWin('/main/popup/setup_1.php','setup','532','550','yes');
		return false;
	}
}

function free_chkDownApp(){
	
	try{	
		WebCtrl.CheckInstall();
		return true;
	}catch(e){
		openWin('/main/popup/setup_1.php','setup','532','550','yes');
		return false;
	}
}


function  viewFlash(sURL, sName, sFeatures)
{ 
     var FLASHCAB = "http://download.macromedia.com/pub/shockwave/cabs/flash/swflash.cab"; 
	 var FLASHCID = "CLSID:D27CDB6E-AE6D-11CF-96B8-444553540000"; 
	 var FLASHVER = "8,0,0,0"; 

	 var sFeature; 
	 var sWidth  = "100%"; 
	 var sHeight  = "100%"; 
	 var pmBoolean = "false"; 
	 var sTempArray; 
	 var sParamTag = ""; 

	sFeature = sFeatures.split(/\s*,\s*/); 
	for (var i=0; i< sFeature.length ; i++) 
	{ 
		sTempArray = sFeature[i].split(/\s*=\s*/); 
		if (sTempArray[0].toLowerCase() == "width")
		{ 
			//넓이 
			sWidth = sTempArray[1]; 
		}
		else if (sTempArray[0].toLowerCase() == "height")
		{ 
			//높이 
			sHeight = sTempArray[1]; 
		}
		else
		{ 
			//기타 파라메터 처리 
			if (sTempArray[1].toLowerCase() == "yes" || sTempArray[1] == "1" || sTempArray[1].toLowerCase() == "true"){ 
				pmBoolean = "true"; 
			}else if (sTempArray[1].toLowerCase() == "no" || sTempArray[1] == "0" || sTempArray[1].toLowerCase() == "false"){ 
				pmBoolean = "false"; 
			}else{ 
				pmBoolean = sTempArray[1]; 
			} 
			sParamTag = "<PARAM NAME='"+sTempArray[0]+"'VALUE='" + pmBoolean + "'>\n"+sParamTag; 
		} 
	} 

	document.write("<OBJECT ID='"+sName+"' NAME='"+sName+"' CLASSID='"+FLASHCID+"' CODEBASE='"+FLASHCAB+"#version="+FLASHVER+"' WIDTH='"+sWidth+"' HEIGHT='"+sHeight+"'>"); 
	document.write("<PARAM NAME='movie' VALUE='" + sURL + "'>"); 
	document.write('<param name="wmode" value="transparent" >');
	document.write(sParamTag); 
	document.write("<EMBED SRC='"+sURL+"' MENU='false' WIDTH='"+sWidth+"' HEIGHT='"+sHeight+"' ID='"+sName+"' NAME='"+sName+"' TYPE='application/x-shockwave-flash' PLUGINSPAGE='http://www.macromedia.com/go/getflashplayer' wmode='transparent' />") 
	document.write("</OBJECT>"); 
}

function include_script(type, defer, src) { 
	var script = document.createElement("script"); 
	script.type = type, script.defer = defer; 
	script.src = src; 
	script.charset = 'euc-kr'; 
	document.getElementsByTagName('head')[0].appendChild(script); 
	return script; 
} 


function showBanner(ob){
	
	var ads_info = result.adsData[0];
	if((ads_info.ads_id==null && ads_info.ads_id=='') || ( ads_info.login=='2' && !GetCookie('mid'))) return;
	if(ob.id==GetCookie('bn')) return;

	var closeStr ='';
	var targetId=ob.id;
	if(ads_info.close=='true'){
		closeStr += "<div style='position:absolute;width:"+ads_info.width+";padding-top:"+ads_info.height+";text-align:right'><table border=0 width=100% cellspacing=0 cellpadding=0><tr><td align='right' bgcolor='#FFFFFF'><input type='checkbox' name='today_no' value='y'><img src='/main/image/index/no.gif' align='absmiddle'><img src='/main/image/index/close.gif' style='cursor:hand' align='absmiddle' onclick=\"hiddenBn('"+ob.id+"')\"></td></div>";

		var closeStr2= " onclick=\"$('"+ob.id+"').style.display='none';\" ";
	}
	if(ads_info.ads_id){
		switch (ads_info.type) {
			case 'img':
				ob.innerHTML="<div style='position:absolute;background-color:transparent'><a href='#null' onclick=\"open_ad('"+ads_info.abs_path+"clickcount.php?ads_id="+ads_info.ads_id+"','"+ads_info.target+"','"+ads_info.login+"','"+ads_info.close+"','"+ob.id+"')\"><img src='"+ads_info.abs_path+"file/"+ads_info.src+"' width='"+ads_info.width+"' height='"+ads_info.height+"' alt='"+ads_info.alt+"' border=0></a></div>"+closeStr;
			break;
			case 'swf':
				var flaTong = ob.id+'_tong';
				var flaLink = ob.id+'_link';
				swf_str = "";
				swf_str += "<OBJECT classid='clsid:D27CDB6E-AE6D-11cf-96B8-444553540000' codebase='http://download.macromedia.com/pub/shockwave/cabs/flash/swflash.cab#version=6,0,0,0' WIDTH='"+ads_info.width+"' HEIGHT='"+ads_info.height+"' id='z_div' ALIGN=''><param name='wmode' value='transparent'><PARAM NAME=movie VALUE='"+ads_info.abs_path+"file/"+ads_info.src+"'> <PARAM NAME=quality VALUE=high> <PARAM NAME=bgcolor VALUE=#FFFFFF> <EMBED src='"+ads_info.abs_path+"file/"+ads_info.src+"' quality=high bgcolor=#FFFFFF width='"+ads_info.width+"' height='"+ads_info.height+"' NAME='z_div' ALIGN='' TYPE='application/x-shockwave-flash' PLUGINSPAGE='http://www.macromedia.com/go/getflashplayer'></EMBED></OBJECT>";
				include_script('text/javascript',true,'http://filejo.com/main/js/active_fla.js');
				
				ob.innerHTML = "<div id='"+flaTong+"' style='z-index:0;position:absolute'>"+swf_str+"</div><div id='"+flaLink+"' style='width:"+ads_info.width+";height:"+ads_info.height+";position:absolute;background-color:#FFFFFF;cursor:hand;z-index:9;filter:alpha(opacity=0)'><a href='#null' onclick=\"open_ad('"+ads_info.abs_path+"clickcount.php?ads_id="+ads_info.ads_id+"','"+ads_info.target+"','"+ads_info.login+"','"+ads_info.close+"','"+ob.id+"')\"><div style='width:"+ads_info.width+";height:"+ads_info.height+";cursor:hand;'>&nbsp;</div></a></div>"+closeStr;
				
			break;
		}
	}
	ads_info='';
	result.adsData[0]='';
}


function open_ad(url,target,login,bn_close,bnid){
	if(login==1 && !GetCookie('mid')){
		alert('로그인 후 이용해주십시요..     ');
		return;
	}else{
		if(target=='_blank'){
			window.open(url,'advertisement','');
			if(bn_close=='true'){
				$(bnid).style.display='none';
			}
		}else if(target=='_self'){
			self.location.href=url;
		}
	}
}

function getRealOffsetLeft(o){
	return o ? o.offsetLeft + getRealOffsetLeft(o.offsetParent) : 0; 
}

function rePlace(targetId,bnId,setLeft,setTop){			//loginBox , banner_1
	
	try {
		tb_zone = getRealOffsetLeft($(targetId));
		tb_top = $(targetId).offsetTop;
		$(bnId).style.left = tb_zone+setLeft;
		$(bnId).style.top = tb_top+setTop; 
	} catch(e) { 
		// Do nothing 
	}
}

function inits_layer(targetId,bnId,setLeft,setTop){
	rePlace(targetId,bnId,setLeft,setTop);
	setTimeout("inits_layer('"+targetId+"','"+bnId+"',"+setLeft+","+setTop+")",100);
}

function fireCookie( name, value, expiredays){
	var todayDate = new Date();
	todayDate.setDate( todayDate.getDate() + expiredays);
	document.cookie = name + '=' + escape( value ) + '; path=/; expires=' + todayDate.toGMTString() + ';'
}

function hiddenBn(targetId){
	if(document.all['today_no'].checked==true){
		fireCookie('bn',targetId,86400);
	}
	$(targetId).style.display='none';
}