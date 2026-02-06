/*
201804
dependency
- upload_service.js
*/

function mmsv_upload_ctrl(config) {
  var GLOBAL = {
    config: {
      form: {
        formWrite: {
          name: '#mmsvFormWrite',
          val: {
            point: 'input[name=set_point]',
            sum_size: 'input[name=sum_size]',
            capture_w: 'input[name=pic_w]',
            capture_h: 'input[name=pic_h]',
			videogif_w: 'input[name=gif_w]',
            videogif_p: 'input[name=gif_p]',	
            bcode: 'input[name=B_code]'
          },
          html: {
            total_size: '#tot_size'
          },
          select: {
            upload_list: '#mmsv_upload_list'
          }
        },
        formTranse: {
          name: '#mmsvFormTrans'
        },
        tableFilelist: {
          name: '#mmsvTableFilelist'
        },
      },
      button: {
        selectFile: '#btnSelectFile',
        selectFolder: '#btnSelectFolder',
        capture: '.cap_btn',
		upload: '#register',
		reupload: '#reupload'
      },
	  button2: {
        selectFile: '#btnSelectFile',
        selectFolder: '#btnSelectFolder',
        videogif: '.gif_btn',
		upload: '#register',
		reupload: '#reupload'
      },  
      filelist: {
        rows: ".file_find>ul",
        row: ".file_row",
        selectedClass: "on",
        rowClass: "file_row",
        none: ".tac"
      },
      id: {
        settupBanner: "#setup_banner",
        settupBannerUrl: "#setup_banner_url"
      },
      byteLimitOfFileName: 150
    },
    lock: {
      ctrl: false,
      api_service: false
    },
    lockTimer: {
    },
    api_service: undefined
  };
  if (config) {
    GLOBAL.api_service = (typeof config.api_service !== 'undefined')?config.api_service:GLOBAL.api_service
  }
  if (typeof console == "undefined") { console = {}; }
  if (typeof console.log == "undefined") { console.log = function(){}; }
  if (typeof Array.isArray === 'undefined') {
    Array.isArray = function(obj) {
      return Object.prototype.toString.call(obj) === '[object Array]';
    }
  }

  $(document).ready(function() {

    GLOBAL.api_service.installCheck( function(err, res) {

      if (err) {
        if (err == "unequal version") {
          alert('업로드 프로그램이 업데이트 되어 재설치가 필요합니다.');
        }
        GLOBAL.api_service.installInfo( function(err, res) {
          if (err) {
            return;
          }
			
			//alert(res.main.downloadUrl);
          $(GLOBAL.config.id.settupBannerUrl).attr("href", res.main.downloadUrl);
          $(GLOBAL.config.id.settupBanner).show();
        });
      }
    });

    $(GLOBAL.config.button.selectFile).click( function() {
		if (impl.lock('api_service'))
		{
			GLOBAL.api_service.fileselect( function(err, res) {
				impl.unlock('api_service');
				if (err) 
				{
					alert('파일선택에 실패하였습니다!'+err);
					return;
				}
				console.log(res);
				
				if (res.list) 
				{
					impl.clear_filelist();
					impl.append_filelist(res.list);
				}
			});
		}
    });
    $(GLOBAL.config.button.selectFolder).click( function() {
		if (impl.lock('api_service')) 
		{
			GLOBAL.api_service.folderselect( function(err, res) {
				impl.unlock('api_service');
				if (err) 
				{
					alert('폴더선택에 실패하였습니다.'+err);
					return;
				}
				console.log(res);
				if (res.list) 
				{
					impl.clear_filelist();
					impl.append_filelist(res.list);
				}
			});
		}
    });

    $(GLOBAL.config.button.capture).click( function() {

		if ($(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.bcode).val() == 'BD_AD') {
			alert('성인컨텐츠는 스크린샷 규정 위반으로 제재사유가 될 수 있으므로 스크린샷 추출 서비스를 지원하지 않습니다.');
			return;
		}

		var fileFullPath = impl.get_select_file_filelist();
		var w = $(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.capture_w).val();
		var h = $(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.capture_h).val();

		if (!fileFullPath || !w || !h) 
		{
			alert('동영상 파일을 선택해 주세요.');
			return;
		}

		//스샷폴더/파일명 특수문자때문에 encode 해서 보냄
		fileFullPath = encodeURIComponent(fileFullPath);
		
		//암호화 처리 (어플쪽에서 암호화처리해서 보내달라고 요청함)
		$.post("/module/app_seed_cbc.php",{"type":"enc", "data" : fileFullPath}, function(data){
			
			fileFullPath = data;

			var req = {
				'fileFullPath': fileFullPath,
				'x': w,
				'y': h 
			};
			console.log(req);

			if (impl.lock('api_service')) {
				GLOBAL.api_service.screenshot( JSON.stringify(req), function(err, res) {
				  impl.unlock('api_service');

				  console.log(err, res);
				  var targetImage = res;
				  if (res && Array.isArray(res.imagelist)) {
					for (var i=0; i<res.imagelist.length; i++) {
					  targetImage = res.imagelist[i];
					  break;
					}
				  }

				  //cdn 이미지로 경로변경해줘야 함
				  targetImage.imageurl = targetImage.imageurl.replace('http://image','https://hw-dimg');

				  var imgArr = [];
				  try {
					  p(targetImage);
					var resolutionThum = targetImage.thumbnailsize.split("x");

					imgArr.push({src:targetImage.imageurl, w: resolutionThum[0], h: resolutionThum[1]});
				  } catch (exception) {
					console.log('err', exception);
				  }
				  impl.append_image(imgArr);
				  /*
				  impl.append_image([{src:'/skin_new/img/board/upload/bt_add_image.gif', w: '100',h: '100'}]);
					if (err) {
					  alert('screenshot'+err);
					return;
				  }
				  console.log(res);
				  */
				});
			  }

		});
     
    });

	$(GLOBAL.config.button2.videogif).click( function() {

		if ($(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.bcode).val() == 'BD_AD') {
			alert('성인컨텐츠는 GIF추출 규정 위반으로 제재사유가 될 수 있으므로 스크린샷 추출 서비스를 지원하지 않습니다.');
			return;
		}

		var fileFullPath = impl.get_select_file_filelist();
		var w = $(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.videogif_w).val();
		var p = $(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.videogif_p).val();

		if (!fileFullPath || !w || !p) 
		{
			alert('동영상 파일을 선택해 주세요!');
			return;
		}

		//스샷폴더/파일명 특수문자때문에 encode 해서 보냄
		fileFullPath = encodeURIComponent(fileFullPath);
		
		//암호화 처리 (어플쪽에서 암호화처리해서 보내달라고 요청함)
		$.post("/module/app_seed_cbc.php",{"type":"gif_enc", "data" : fileFullPath}, function(data){
			
			fileFullPath = data;

			var req = {
				'fileFullPath': fileFullPath,
				'width': w,
				'count': p 
			};
		
			console.log(req);

			// AJAX 요청을 보냅니다.
			$.ajax({
				url: 'http://127.0.0.1:8911/yesfile/videogif',
				type: 'POST',
				// contentType: 'application/json',
				dataType: 'json',
				data: JSON.stringify(req),
				success: function(res) {
					// 성공적으로 응답을 받았을 때 실행될 코드를 작성합니다.
					// console.log('요청이 성공적으로 완료되었습니다.');
					console.log('응답 데이터:', res);

					var targetImage = res;
					if (res && Array.isArray(res.image_list)) {
					  for (var i=0; i<res.image_list.length; i++) {
						targetImage = res.image_list[i];

								//cdn 이미지로 경로변경해줘야 함
								targetImage.imageurl = targetImage.image_url.replace('http://image','https://hw-dimg');
			
								var imgArr = [];
								try {
			
								var resolution_width = targetImage.image_width;
								var resolution_height = targetImage.image_height;
			
								imgArr.push({src:targetImage.imageurl, w: resolution_width, h: resolution_height});
								} catch (exception) {
								console.log('err', exception);
								}
								impl.append_image(imgArr);




						// break;
					  }
					}
  


				},
				error: function(xhr, status, error) {
					// 요청이 실패했을 때 실행될 코드를 작성합니다.
					console.error('요청이 실패했습니다.');
					console.error('에러:', error);
				}
			});

		});
     
    });	

  });
	
  $(GLOBAL.config.button.upload).click( function() {
		
		var chk = sendit();

		if(chk == true)
		{	
			//serialize checkbox 값못가져오는버그때문에
			if($('#adult_chk').is(':checked'))
			{
				 $('#adult_chk').val('Y');
			}
			if($('#adult_chk').is(':checked')){
				 $('#adult_chk').val('Y');
			}

			var $data = $("#mmsvFormWrite").serialize();

			if (impl.lock('api_service')) {

				//$data = {"type":"upload", "mmsv_files":$("#mmsv_files").val()};

				$.post("/module/contents/upload.php",$data,function(data){

					
					if( isEmpty(data.msg) == false )
					{
						alert(data.msg);

						if( isEmpty(data.link) == false )
						{
							opener.location.href = data.link;
							return false;
						}

						return false;
					}
					else
					{
						GLOBAL.api_service.upload(data['data'], function(err, res) {
							p(err);
							p(res);
							impl.unlock('api_service');

							self.close();
							//if (cb) { cb(err,res); }
						});
					}

				},"json");
				//});
			 
			}

			return false;
		}

		//sendit();

	   //var data = JSON.stringify($("#mmsvFormWrite").serialize());

	   //p(data);

		//if (impl.lock('api_service')) {
		//  GLOBAL.api_service.upload(data, function(err, res) {
		//	  p(err);
		//	  p(res);
		//	impl.unlock('api_service');
		//	//if (cb) { cb(err,res); }
		//  });
		//}

  });

  this.addImage = function() {
    if (impl.lock('api_service')) {
      GLOBAL.api_service.addimage( function(err, res) {
        impl.unlock('api_service');
        console.log(err, res.imagelist);
        if (res && Array.isArray(res.imagelist)) {
          var imgArr = [];
          for (var i=0; i<res.imagelist.length; i++) {

			//cdn 이미지로 경로변경해줘야 함
			res.imagelist[i].imageurl = res.imagelist[i].imageurl.replace('http://image','https://hw-dimg');

            try {
              var resolutionThum = res.imagelist[i].thumbnailsize.split("x");
              //imgArr.push({src:res.imagelist[i].imageurl, w: resolutionThum[0], h: resolutionThum[1]});
			  
			  //가로가 크면 100%로 맞춤 작으면 그대로
			  if(resolutionThum[0] > 716)
			  {
				 imgArr.push({src:res.imagelist[i].imageurl, w: "100%", h: ""});
			  }
			  else
			  {
				imgArr.push({src:res.imagelist[i].imageurl, w: "", h: ""});
			  }

            } catch (exception) {
              console.log('err', exception);
            }
          }
          impl.append_image(imgArr);
        }
      });
    }
  }

  //이어올리기
  this.doUpload = function(idx, cb) {

	$data = {"type":"linkup", "bbs_no":idx};
	$.post("/module/contents/upload.php",$data,function(data){
		if (impl.lock('api_service')) {
		  GLOBAL.api_service.upload(data['data'], function(err, res) {
			  p(err);
			  p(res);
			impl.unlock('api_service');
			if (cb) { cb(err,res); }
		  });
		}
	},"json");
  }

 // //이어올리기
 // $(GLOBAL.config.button.reupload).click( function() {

 // //this.reupload = function(bbs_no) {
	
	//$data = {"type":"linkup", "bbs_no":"32902022"};
	//$.post("/module/contents/upload.php",$data,function(data){
	//	
	//	if (impl.lock('api_service')) {
	//		GLOBAL.api_service.upload(data['data'], function(err, res) {
	//		
	//			impl.unlock('api_service');

	//			//self.close();
	//			//if (cb) { cb(err,res); }
	//		});
	//	}
	//},"json");
 // });
 ////}



  var impl = {
    lock: function(service) {
      if (typeof service == 'undefined' || service == null) {
        service = 'ctrl'
      }
      if (GLOBAL.lock[service]) {
        return false;
      }
      if (service == 'api_service') {
        GLOBAL.lockTimer[service] = setTimeout(function() {
          GLOBAL.lock[service] = false;
        }, 3000);
      }
      return GLOBAL.lock[service] = true;
    },

    unlock: function (service) {
      if (typeof service == 'undefined' || service == null) {
        service = 'ctrl'
      }
      if (GLOBAL.lockTimer[service]) {
        clearTimeout(GLOBAL.lockTimer[service]);
      }
      GLOBAL.lock[service] = false;
    },

    clear_filelist: function() {
		var target = GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.select.upload_list;

		if ($(target).length < 1) 
		{
			return false;
		}
		if ($(target+' option').length < 1) 
		{
			return false;
		}
		for (var i = $(target+' option').length-1; i >= 1; i--) 
		{
			$($(target+' option')[i]).remove();
		}

		target = GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.select.upload_list;
		$(GLOBAL.config.filelist.row).each(function(){
			$(this).remove();
		});
		$(GLOBAL.config.filelist.none).css('display', 'flex');
    },


    one_select_filelist: function(select) {
		
		$(GLOBAL.config.filelist.row).each(function() 
		{
			if (this == select) 
			{
				$(this).attr('class', GLOBAL.config.filelist.rowClass+' '+GLOBAL.config.filelist.selectedClass);
			}
			else 
			{
				$(this).attr('class', GLOBAL.config.filelist.rowClass);
			}
		});
    },
    
    get_select_file_filelist: function() {
		var $row = $(GLOBAL.config.filelist.row);
		for (var i = 0; i< $row.length; i++) 
		{
			var arClass = $($row[i]).attr('class').split(' ');
			for (var iClass=0; iClass<arClass.length; iClass++) 
			{
				if (GLOBAL.config.filelist.selectedClass == arClass[iClass]) 
				{
					return $($row[i]).attr('target');
					break;
				}
			}
		}
		return false;
    },

	append_filelist: function(list) {
		var targetPath = "";
		var preFix = "&nbsp;";
		var total_size = 0;
		for (var i=0; i<list.length; i++) 
		{
			var info = list[i];
			info.localpath = decodeURIComponent(info.localpath);
			info.savepath = decodeURIComponent(info.savepath);

			if (targetPath != info.savepath) 
			{
				var arPath = info.savepath.split('\\');
				var tempPath = undefined;
				preFix = "";
				for (var iPath=0; iPath<arPath.length; iPath++)
				{
					preFix += "&nbsp;";
					if (tempPath) 
					{
						tempPath += '\\' + arPath[iPath];
					} 
					else
					{
						tempPath = arPath[iPath];
					}
					
					if (targetPath.indexOf(tempPath) != 0) 
					{
						var row = '';
						row += '';

						row += '<li class="'+GLOBAL.config.filelist.rowClass+'" target="'+ info.localpath + "\\" + info.file.filename +'">';
							row += '<div class="file_left" >';
								row += preFix + '<img src="/img/contents/board/icon_folder01.gif" alt="폴더"/> ' + arPath[iPath];
							row += '</div>';
						row += '</li>';

						//var row = "<div class='"+GLOBAL.config.filelist.rowClass+"'>";
						//row += "<ul><li>"+preFix+"<img src='/skin_new/img/board/fileshare/icon_folder01.gif'> "+arPath[iPath]+"</li><li></li></ul></div>";

						p(row);
						$(GLOBAL.config.filelist.rows).append(row);
					}
				}
				
				preFix += "&nbsp;&nbsp;";
				targetPath = info.savepath;
			}

			if (Array.isArray(info.file)) 
			{
				var fStop = false;
				for (var iFile=0; iFile<info.file.length; iFile++) 
				{
					info.file[iFile].filename = decodeURIComponent(info.file[iFile].filename);
					if (this._append_file_hidden(info.localpath, info.savepath, info.file[iFile].filename, info.file[iFile].filesize, info.file[iFile].md5sum)) 
					{
						total_size += Number(info.file[iFile].filesize);

						var row = "";
						row += '<li class="'+GLOBAL.config.filelist.rowClass+'" target="'+ info.localpath + "\\" + info.file[iFile].filename +'">';
							row += '<div class="file_left">';
								row += preFix + '<img src="/img/contents/board/icon_disk01.gif" alt="파일"/> ';
								row += '<span>'+info.file[iFile].filename+'</span>';
							row += '</div>';
							row += '<div class="file_right">';
								row += '<span>'+this.size_to_capacity(info.file[iFile].filesize)+'</span>';
							row += '</div>';
						row += '</li>';

						//var row = "<div class='"+GLOBAL.config.filelist.rowClass+"' target='"+info.localpath+"\\"+info.file[iFile].filename+"'>";
						//row += "<ul><li>"+preFix+"<img src='/skin_new/img/board/fileshare/icon_disk01.gif'> "+info.file[iFile].filename+"</li>";
						//row += "<li>"+this.size_to_capacity(info.file[iFile].filesize)+"</li></ul></div>";
						$(GLOBAL.config.filelist.rows).append(row);
					}
					else 
					{
						fStop = true;
						break;
					}
				}
				
				if (fStop) 
				{
					break;
				}
			} 
			else 
			{
				/*
					어플쪽에서 한글만 인코딩해서 줌 
					한글 없는 파일일경우 decodeURIComponent 쓰면 오류나서 try 처리
					ex) %EB%82%98%EB%8A%94 SOLO.E23.211215.1080p-NEXT.mp4
						IDOL+E10+211207.720p.WANNA+!@#$%^&.mp4
				*/
				//단일파일
				try {
					info.file.filename = decodeURIComponent(info.file.filename);
				} 
				catch (error) 
				{
					info.file.filename = info.file.filename;
				}

				if (this._append_file_hidden(info.localpath, info.savepath, info.file.filename, info.file.filesize, info.file.md5sum)) 
				{
					total_size += Number(info.file.filesize);

					var row = "";
					row += '<li class="'+GLOBAL.config.filelist.rowClass+'" target="'+ info.localpath + "\\" + info.file.filename +'">';
						row += '<div class="file_left" >';
							row += preFix + '<img src="/img/contents/board/icon_disk01.gif" alt="파일"/> ';
							row += '<span>'+info.file.filename+'</span>';
						row += '</div>';
						row += '<div class="file_right">';
							row += '<span>'+this.size_to_capacity(info.file.filesize)+'</span>';
						row += '</div>';
					row += '</li>';

					$(GLOBAL.config.filelist.rows).append(row);
				} 
				else 
				{
					break;
				}
			}
		}
      
		if (total_size>0) 
		{
			this.update_total_size(total_size);
			this.update_point(total_size);
			$(GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.sum_size).val(total_size);
			$(GLOBAL.config.filelist.none).css('display', 'none');
        
			$(GLOBAL.config.filelist.row).click(this, function(evt) 
			{
				var arClass = $(this).attr('class').split(' ');
				var fSelected = false;
				for (var i=0; i<arClass.length; i++) 
				{
					if (GLOBAL.config.filelist.selectedClass == arClass[i]) 
					{
						fSelected = true;
						break;
					}
				}
          
				if (!fSelected) 
				{

					var li = $(this).find('div');
					if (li.length>1 && li[1].innerHTML.length>1) 
					{
						evt.data.one_select_filelist(this);
						//$(this).attr('class', GLOBAL.config.filelist.rowClass+' '+GLOBAL.config.filelist.selectedClass);
					}
				}
				else 
				{
					$(this).attr('class', GLOBAL.config.filelist.rowClass);
				}
			});
		}
	},

    _append_file_hidden: function(localPath, savePath, fileName, strSize, strHash) 
	{
		
		var target = GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.select.upload_list;

		if ($(target).length < 1) 
		{
			return false;
		}
		if ($(target+' option').length >= 10000) 
		{
			alert("목록 수량이 초과 하였습니다.");
			return false;
		}
		if (!this.fileLengthCheck(savePath+"\\"+fileName, GLOBAL.config.byteLimitOfFileName)) 
		{
			alert("폴더명+파일명은 "+GLOBAL.config.byteLimitOfFileName+"바이트 이하로 등록해 주세요.");
		}

		var iOption = undefined;
		var targetPath = "-1";
		var targetFull = localPath+"\\"+fileName;
		for (var i = 1; i < $(target+' option').length; i++) 
		{
			if ($(target+' option')[i].text == targetFull)
			{
				iOption = i;
				break;
			}
		}
	
		if (savePath.length>0) 
		{
			var arPath = savePath.split('\\');
			if (arPath.length > 1) 
			{
				targetPath = localPath.substring(0, localPath.length-(savePath.length-arPath[0].length));
			} 
			else 
			{
				targetPath = localPath;
			}
		}

		if (iOption) 
		{
			var info = $(target+' option')[i].value.split("||");
			if (info[0] == "-1" || info[0].indexOf(localPath) >= 0) 
			{
				$(target+' option')[i].value = targetPath + "||" + strSize + "||" + targetFull + "||" + strHash; 
			}
		} 
		else 
		{
			var info = "<option value=\""+targetPath + "||" + strSize + "||" + targetFull + "||"+ strHash+"\">";
			info += targetFull;
			info += "</option>";
			$(target).append(info);
		}

		return true;
    },

    size_to_capacity: function(size) {
      if(size=='' || size == 0) { return '0B'; }
      else if(size<1024) { return size+'B'; }
      else if(size / Math.pow(1024, 2) < 1) { return (size / 1024, 2).toFixed(2)+'KB'; }
      else if(size / Math.pow(1024, 3) < 1) { return (size / Math.pow(1024, 2)).toFixed(2)+'MB'; }
      else if(size / Math.pow(1024, 4) < 1) { return (size / Math.pow(1024, 3)).toFixed(2)+'GB'; }
      else { return (size / Math.pow(1024, 4)).toFixed(2)+'TB'; }
      return '0Byte'; 
    },

    update_total_size: function(total_size) {
      var target = GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.html.total_size;
      if ($(target).length < 1) {
        return;
      }
      $(target).html(this.size_to_capacity(total_size));
    },

    update_point: function(total_size) {
      var target = GLOBAL.config.form.formWrite.name+" "+GLOBAL.config.form.formWrite.val.point;
      if ($(target).length < 1) {
        return;
      }
      var spoint = 0;
      if(total_size>0){
        spoint = Math.ceil((total_size / Math.pow(1024, 2)) / 10);
      }
      if(spoint<1){
        $(target).val('');
      }else if( spoint>=0 && spoint<50){
        $(target).val('50');
      }else{
        $(target).val(Math.round(spoint/10)*10);
      }
    },
    
    fileLengthCheck: function(pathname, limit) {
      var b,i,c,s=pathname.slice();
      for(b=i=0; c=s.charCodeAt(i++); b+=c >> 11?2:c >> 7?2:1){}; // 바이트
      if(b > limit){
          return false;
      }
      return true;
    },

    resize_image_size: function(iw, ih) {
      var w = 700;		//크기제한
      var h = 4000;		//크기제한
      var resizeW;
      var resizeH;

      if (iw > w || ih > h) {
        if (iw > ih) {
          resizeW = iw > w ? w : iw;
          resizeH = Math.round((ih * resizeW) / iw);
        }
        else {
          resizeH = ih > h ? h : ih;
          resizeW = Math.round((iw * resizeH) / ih);
        }
      }
      else {
        resizeW = iw;
        resizeH = ih;
      }
      if(resizeW>w){resizeW=w;}
      if(resizeH>h){resizeH=h;}
      return {w: resizeW, h: resizeH};
    },

    append_image: function(target) {
      /*
      if (!Array.isArray(target)) {
        target = [target];
      }
      */

		for (var i=0; i<target.length; i++) 
		{
			var size = this.resize_image_size(target[i].w, target[i].h);
			//p(top);
			//p(parent);
			//p(opener);
			//p(window);
			top.pasteHTML( "<img src='"+target[i].src+"' width='"+size.w+"' height='"+size.h+"'>" );
		}

    }

  }


}
