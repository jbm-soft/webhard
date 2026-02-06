/**
* Created by Administrator on 2015-08-02.
*/
include("/design/js/socket.io-2.3.1.js");

var g_Socket = "";
var g_isHTML5 = true;
var g_vConnStr = "";
var g_mapCallbackFunc = new Object();
var g_Port = 0;
var g_vTryCnt = 0;
var g_process_state = false;
const MAX_TRY_CNT = 3;

function get_version_of_IE(){
	if(navigator.appName == "Microsoft Internet Explorer"){
		return 10;
	}
	else if(agent.search( "trident" ) > -1){
		return 11;
	}
	else return -1;

	return -1;
}

function connect(v_IP, v_Port, v_fnConnRes){
	g_vConnStr = "http://" + v_IP + ":" + v_Port;
	var fn = window[v_fnConnRes];
	g_Port = v_Port;

	if(ieBrowser == false){
		$.browserType.init();

		if(get_version_of_IE() > 0 || $.browserType.isSafari() == true || $.browserType.isUnsupportChorme()){
			ajaxSend(g_vConnStr, "GET", "method=connect", "jsonp_callback", "jsonp", "");
			g_isHTML5 = false;
		}
		// HTML5
		else{
			if(g_Socket != ""){
				g_Socket.close();
			}
			g_Socket = io.connect(g_vConnStr, {transports: ["websocket"], "reconnection": false});

			g_Socket.on("connect", function(){
				g_vTryCnt = 0;
				if(typeof fn == "function")
					fn(true, 0, 0);
			});

			g_Socket.on("connect_error", function(){
				var bStop = (++g_vTryCnt > MAX_TRY_CNT);

				if(typeof fn == "function")
					fn(false, g_Port, bStop);
			});
		}
	}
}

function set_error(v_fnErr){
	if(g_Socket == "")
		return;

	g_Socket.on("error", function(err){
		var fn = window[v_fnErr];
		if(typeof fn == "function"){
			fn(err);
		}
	});
}

function set_action(v_action, v_fn){
	if(g_isHTML5){
		if(g_Socket == "")
			return;

		g_Socket.on(v_action, function(vData){
			var fn = window[v_fn];
			if(typeof fn == "function"){
				fn(vData);
			}
		});
	}
	else{
		set_callback(v_action, v_fn);
	}
}

function send_data(v_cmd, v_Data, v_Data_jp){
	g_process_state = false;

	if(g_isHTML5){
		g_Socket.emit(v_cmd, v_Data);

		if(g_Socket != "" && v_cmd == "start_down"){
			g_Socket.close();
		}
	}
	else{
		ajaxSend(g_vConnStr, "GET", "method=" + v_cmd + "&data=" + JSON.stringify(v_Data_jp), "jsonp_callback", "jsonp", "");
	}

	g_process_state = true;
}

function jsonp_callback(v_Result, v_Data){
	if(!v_Result){
		Client_check = "N";
		return;
	}
	var vAction = v_Data["result"];
	var vData = v_Data["data"];

	var fn = window[get_callback(vAction)];

	if(typeof fn != "function")
		return;

	if(vData != undefined){
		vData = JSON.stringify(vData);
	}
	fn(vData);
}

function set_callback(v_action, v_fn){
	g_mapCallbackFunc[v_action] = v_fn;
}

function get_callback(v_action){
	return g_mapCallbackFunc[v_action];
}