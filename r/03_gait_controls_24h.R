# Like-for-like control: whole noon-to-noon windows vs the event's whole-window slope.
raw <- read.csv("data/health_records.csv"); raw <- raw[raw$metric=="step_length_in",]
raw$t <- as.POSIXct(substr(raw$start,1,19),tz="UTC"); raw$value<-as.numeric(raw$value)
res<-do.call(rbind,lapply(0:105,function(k){d0<-as.Date("2026-08-01")+k; s0<-as.POSIXct(paste(d0,"12:00:00"),tz="UTC")
 x<-raw[raw$t>=s0&raw$t<s0+24*3600,]; if(nrow(x)<20) return(NULL); x$h<-as.numeric(difftime(x$t,s0,units="hours"))
 if(diff(range(x$h))<12) return(NULL); data.frame(date=d0,n=nrow(x),slope=coef(lm(value~h,x))[2])}))
res$event<-res$date==as.Date("2026-11-14"); write.csv(res,"r/gait_control_windows_24h.csv",row.names=FALSE)
e<-res$slope[res$event]; o<-res$slope[!res$event]
cat(sprintf("24h windows: event %.3f; n controls %d; at least as negative %d (%.0f%%); median %.2f\n",e,length(o),sum(o<=e),100*mean(o<=e),median(o)))
