# Is the Gauntlet-night stride trend unusual against ordinary 6pm-noon windows?
raw <- read.csv("data/health_records.csv"); raw <- raw[raw$metric=="step_length_in",]
raw$t <- as.POSIXct(substr(raw$start,1,19),tz="UTC"); raw$value<-as.numeric(raw$value)
raw <- raw[raw$t>=as.POSIXct("2026-08-01",tz="UTC") & raw$t<as.POSIXct("2026-11-16",tz="UTC"),]
res<-do.call(rbind,lapply(0:105,function(k){d0<-as.Date("2026-08-01")+k; s0<-as.POSIXct(paste(d0,"18:00:00"),tz="UTC")
 x<-raw[raw$t>=s0&raw$t<s0+18*3600,]; if(nrow(x)<20) return(NULL); x$h<-as.numeric(difftime(x$t,s0,units="hours"))
 data.frame(date=d0,n=nrow(x),span=diff(range(x$h)),slope=coef(lm(value~h,x))[2],mean=mean(x$value))}))
res$event<-res$date==as.Date("2026-11-14"); write.csv(res,"r/gait_control_windows.csv",row.names=FALSE)
e<-res[res$event,]; o<-res[!res$event,]; print(e,row.names=FALSE)
for (nm in c("all controls","controls spanning >=12h")) {x<-if(nm=="all controls") o else o[o$span>=12,]
 cat(sprintf("%s: n=%d, slopes as negative or more: %d (%.0f%%), median slope %.2f\n",nm,nrow(x),sum(x$slope<=e$slope),100*mean(x$slope<=e$slope),median(x$slope)))}
