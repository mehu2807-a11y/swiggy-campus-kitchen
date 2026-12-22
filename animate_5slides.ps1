# Applies crisp, keynote-style native PowerPoint entrance animations to all 5 slides
# while preserving existing p159:morph cross-slide transitions on Slides 2-5.
param(
    [string]$PptxPath = "d:\Swiggy\Swiggy_Campus_Kitchen_Submission_5Slides.pptx"
)

$ErrorActionPreference = "Stop"

# PowerPoint MsoAnimEffect constants (verified on PowerPoint 16.0)
$FX_FADE   = 10
$FX_WIPE   = 22
$FX_ZOOM   = 23
$FX_ASCEND = 42

# Trigger types
$TRIG_WITH = 2   # msoAnimTriggerWithPrevious
$TRIG_AUTO = 3   # msoAnimTriggerAfterPrevious

# MsoAnimDirection: 1=Up/Bottom, 2=Right/Left, 3=Down/Top, 4=Left/Right (verified in XML check)
$DIR_FROM_LEFT   = 2
$DIR_FROM_BOTTOM = 1

function Get-ShapeMap($slide) {
    $map = @{}
    foreach ($sh in $slide.Shapes) {
        $map[$sh.Name] = $sh
    }
    return $map
}

function Add-AnimGroup($slide, $map, [string[]]$names, [int]$effect, [double]$delay, [double]$dur, [ref]$firstRef, [int]$dir = 0) {
    foreach ($n in $names) {
        if (-not $map.ContainsKey($n)) {
            continue
        }
        $sh = $map[$n]
        $trig = if ($firstRef.Value) { $TRIG_AUTO } else { $TRIG_WITH }
        $fx = $slide.TimeLine.MainSequence.AddEffect($sh, $effect, 0, $trig)
        $fx.Timing.Duration = [single]$dur
        $fx.Timing.TriggerDelayTime = [single]$delay
        if ($dir -gt 0 -and $effect -eq $FX_WIPE) {
            try { $fx.EffectParameters.Direction = $dir } catch {}
        }
        $firstRef.Value = $false
    }
}

function Clear-Animations($slide) {
    $seq = $slide.TimeLine.MainSequence
    for ($i = $seq.Count; $i -ge 1; $i--) {
        $seq.Item($i).Delete()
    }
}

$pp = New-Object -ComObject PowerPoint.Application
$pres = $pp.Presentations.Open($PptxPath, $false, $false, $false)

try {
    # ------------------------------------------------------------------
    # SLIDE 1 — Campus Insight (fade-in slide entry + crisp stagger)
    # ------------------------------------------------------------------
    $s1 = $pres.Slides.Item(1)
    Clear-Animations $s1
    # Gentle fade entry transition on Slide 1 (no previous slide to morph from)
    $s1.SlideShowTransition.EntryEffect = 3849  # ppEffectFadeSmoothly
    $s1.SlideShowTransition.Speed = 2           # ppTransitionSpeedMedium
    $m1 = Get-ShapeMap $s1
    $f1 = $true

    Add-AnimGroup $s1 $m1 @('#s1-ey') $FX_FADE 0.00 0.35 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-t','#s1-h') $FX_ASCEND 0.08 0.48 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-s') $FX_FADE 0.16 0.40 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('!!actor-plate') $FX_ZOOM 0.18 0.55 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-kpi','#s1-kn','#s1-kp','#s1-kdiv','#s1-kc') $FX_ASCEND 0.28 0.52 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-chbg','#s1-cht','#s1-ch') $FX_ASCEND 0.40 0.52 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-r-0','#s1-ra-0','#s1-rt-0','#s1-rb-0') $FX_ASCEND 0.48 0.45 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-r-1','#s1-ra-1','#s1-rt-1','#s1-rb-1') $FX_ASCEND 0.56 0.45 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-r-2','#s1-ra-2','#s1-rt-2','#s1-rb-2') $FX_ASCEND 0.64 0.45 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-r-3','#s1-ra-3','#s1-rt-3','#s1-rb-3') $FX_ASCEND 0.72 0.45 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-bcard','#s1-bc') $FX_ASCEND 0.80 0.45 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-p1','#s1-p2','#s1-p3') $FX_FADE 0.90 0.35 ([ref]$f1)
    Add-AnimGroup $s1 $m1 @('#s1-gh') $FX_WIPE 0.98 0.38 ([ref]$f1) $DIR_FROM_LEFT
    Add-AnimGroup $s1 $m1 @('#s1-xl') $FX_WIPE 1.06 0.38 ([ref]$f1) $DIR_FROM_LEFT
    Add-AnimGroup $s1 $m1 @('#s1-lv') $FX_WIPE 1.14 0.38 ([ref]$f1) $DIR_FROM_LEFT
    Add-AnimGroup $s1 $m1 @('#s1-subnote','#s1-ft','#s1-pg') $FX_FADE 1.22 0.35 ([ref]$f1)

    # ------------------------------------------------------------------
    # SLIDE 2 — Proposed Solution (keeps Morph on !!actors)
    # ------------------------------------------------------------------
    $s2 = $pres.Slides.Item(2)
    Clear-Animations $s2
    $m2 = Get-ShapeMap $s2
    $f2 = $true

    Add-AnimGroup $s2 $m2 @('#s2-k') $FX_FADE 0.00 0.32 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-t','#s2-l') $FX_ASCEND 0.06 0.45 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-ph','#s2-sc','#s2-pp','#s2-phh','#s2-phm','#s2-phw','#s2-phi','#s2-phit','#s2-phs','#s2-phq','#s2-phc','#s2-phd') $FX_ZOOM 0.16 0.50 ([ref]$f2)
    for ($i = 0; $i -lt 4; $i++) {
        $grp = @("#s2-c-$i","#s2-ca-$i","#s2-ck-$i","#s2-ch-$i","#s2-cb-$i")
        Add-AnimGroup $s2 $m2 $grp $FX_ASCEND (0.24 + $i * 0.10) 0.44 ([ref]$f2)
    }
    Add-AnimGroup $s2 $m2 @('#s2-f1','#s2-f1i','#s2-f1k','#s2-f1t','#s2-f1p','#s2-f1s') $FX_ASCEND 0.64 0.46 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-f2','#s2-f2i','#s2-f2k','#s2-f2t','#s2-f2p','#s2-f2s') $FX_ASCEND 0.74 0.46 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-wcard','#s2-wcap','#s2-wimg') $FX_ZOOM 0.80 0.50 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-scbar','#s2-sctx') $FX_FADE 0.90 0.38 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-bot1','#s2-bot2') $FX_ASCEND 0.98 0.40 ([ref]$f2)
    Add-AnimGroup $s2 $m2 @('#s2-note','#s2-ft','#s2-pg') $FX_FADE 1.08 0.35 ([ref]$f2)

    # ------------------------------------------------------------------
    # SLIDE 3 — User Journey & Experience (left-to-right stage cascade)
    # ------------------------------------------------------------------
    $s3 = $pres.Slides.Item(3)
    Clear-Animations $s3
    $m3 = Get-ShapeMap $s3
    $f3 = $true

    Add-AnimGroup $s3 $m3 @('#s3-k') $FX_FADE 0.00 0.32 ([ref]$f3)
    Add-AnimGroup $s3 $m3 @('#s3-t','#s3-sub') $FX_ASCEND 0.06 0.45 ([ref]$f3)
    for ($i = 0; $i -lt 5; $i++) {
        $d = 0.18 + $i * 0.10
        $grp = @("#s3-s-$i","#s3-sn-$i","#s3-st-$i","#s3-sd-$i","#s3-sb-$i")
        Add-AnimGroup $s3 $m3 $grp $FX_ASCEND $d 0.42 ([ref]$f3)
        if ($i -lt 4) {
            Add-AnimGroup $s3 $m3 @("#s3-ar-$i") $FX_WIPE ($d + 0.06) 0.25 ([ref]$f3) $DIR_FROM_LEFT
        }
    }
    Add-AnimGroup $s3 $m3 @('#s3-by','#s3-byt','#s3-byb') $FX_ASCEND 0.76 0.46 ([ref]$f3)
    Add-AnimGroup $s3 $m3 @('#s3-bn','#s3-bnt','#s3-bnb') $FX_ASCEND 0.86 0.46 ([ref]$f3)
    Add-AnimGroup $s3 $m3 @('#s3-shlbl') $FX_FADE 0.96 0.32 ([ref]$f3)
    for ($i = 0; $i -lt 4; $i++) {
        $grp = @("#s3-k-$i","#s3-kt-$i","#s3-kh-$i","#s3-kiL-$i","#s3-ki-$i","#s3-kdiv-$i","#s3-kbL-$i","#s3-kb-$i")
        Add-AnimGroup $s3 $m3 $grp $FX_ASCEND (1.02 + $i * 0.10) 0.45 ([ref]$f3)
    }
    Add-AnimGroup $s3 $m3 @('#s3-ft','#s3-pg') $FX_FADE 1.40 0.32 ([ref]$f3)

    # ------------------------------------------------------------------
    # SLIDE 4 — Business Impact (charts + wiping profit bars + KPIs)
    # ------------------------------------------------------------------
    $s4 = $pres.Slides.Item(4)
    Clear-Animations $s4
    $m4 = Get-ShapeMap $s4
    $f4 = $true

    Add-AnimGroup $s4 $m4 @('#s4-k') $FX_FADE 0.00 0.32 ([ref]$f4)
    Add-AnimGroup $s4 $m4 @('#s4-t','#s4-sub') $FX_ASCEND 0.06 0.45 ([ref]$f4)
    Add-AnimGroup $s4 $m4 @('#s4-wfb','#s4-wfh') $FX_ASCEND 0.18 0.42 ([ref]$f4)
    Add-AnimGroup $s4 $m4 @('#s4-wfi') $FX_WIPE 0.24 0.58 ([ref]$f4) $DIR_FROM_BOTTOM
    Add-AnimGroup $s4 $m4 @('#s4-clb','#s4-clh') $FX_ASCEND 0.30 0.42 ([ref]$f4)
    Add-AnimGroup $s4 $m4 @('#s4-cli') $FX_WIPE 0.36 0.56 ([ref]$f4) $DIR_FROM_LEFT
    Add-AnimGroup $s4 $m4 @('#s4-cln','#s4-clnt') $FX_FADE 0.56 0.40 ([ref]$f4)
    Add-AnimGroup $s4 $m4 @('#s4-gm','#s4-gmk','#s4-gmt','#s4-gmf','#s4-gdiv','#s4-ghd') $FX_ASCEND 0.44 0.46 ([ref]$f4)
    for ($i = 0; $i -lt 4; $i++) {
        $bd = 0.60 + $i * 0.10
        Add-AnimGroup $s4 $m4 @("#s4-bl-$i","#s4-bv-$i","#s4-bt-$i","#s4-bs-$i") $FX_FADE $bd 0.32 ([ref]$f4)
        Add-AnimGroup $s4 $m4 @("#s4-bf-$i") $FX_WIPE ($bd + 0.04) 0.48 ([ref]$f4) $DIR_FROM_LEFT
    }
    for ($i = 0; $i -lt 3; $i++) {
        Add-AnimGroup $s4 $m4 @("#s4-scl-$i","#s4-scv-$i") $FX_FADE (0.98 + $i * 0.07) 0.32 ([ref]$f4)
    }
    Add-AnimGroup $s4 $m4 @('#s4-st1','#s4-st1t') $FX_ASCEND 0.84 0.44 ([ref]$f4)
    Add-AnimGroup $s4 $m4 @('#s4-st2','#s4-st2t') $FX_ASCEND 0.94 0.44 ([ref]$f4)
    for ($i = 0; $i -lt 4; $i++) {
        Add-AnimGroup $s4 $m4 @("#s4-ev-$i","#s4-evl-$i","#s4-evb-$i","#s4-evs-$i") $FX_ASCEND (1.06 + $i * 0.10) 0.45 ([ref]$f4)
    }
    Add-AnimGroup $s4 $m4 @('#s4-ft','#s4-pg') $FX_FADE 1.44 0.32 ([ref]$f4)

    # ------------------------------------------------------------------
    # SLIDE 5 — Execution Plan (4-phase flow + gates cascade + CTAs)
    # ------------------------------------------------------------------
    $s5 = $pres.Slides.Item(5)
    Clear-Animations $s5
    $m5 = Get-ShapeMap $s5
    $f5 = $true

    Add-AnimGroup $s5 $m5 @('#s5-k') $FX_FADE 0.00 0.32 ([ref]$f5)
    Add-AnimGroup $s5 $m5 @('#s5-t') $FX_ASCEND 0.06 0.45 ([ref]$f5)
    for ($i = 0; $i -lt 4; $i++) {
        $d = 0.18 + $i * 0.10
        Add-AnimGroup $s5 $m5 @("#s5-ph-$i","#s5-php-$i","#s5-pht-$i","#s5-phd-$i") $FX_ASCEND $d 0.44 ([ref]$f5)
        if ($i -lt 3) {
            Add-AnimGroup $s5 $m5 @("#s5-pha-$i") $FX_WIPE ($d + 0.06) 0.25 ([ref]$f5) $DIR_FROM_LEFT
        }
    }
    Add-AnimGroup $s5 $m5 @('#s5-cost','#s5-chd','#s5-cbig','#s5-cres','#s5-cdiv','#s5-crevL','#s5-crevV','#s5-c69L','#s5-c69V','#s5-cnote') $FX_ASCEND 0.60 0.46 ([ref]$f5)
    for ($i = 0; $i -lt 4; $i++) {
        Add-AnimGroup $s5 $m5 @("#s5-crl-$i","#s5-crv-$i") $FX_FADE (0.72 + $i * 0.06) 0.30 ([ref]$f5)
    }
    Add-AnimGroup $s5 $m5 @('#s5-dep','#s5-depk','#s5-depb') $FX_ASCEND 0.72 0.44 ([ref]$f5)
    Add-AnimGroup $s5 $m5 @('#s5-rsk','#s5-rskk','#s5-rskb') $FX_ASCEND 0.82 0.44 ([ref]$f5)
    Add-AnimGroup $s5 $m5 @('#s5-met','#s5-metk','#s5-mets') $FX_ASCEND 0.88 0.44 ([ref]$f5)
    for ($i = 0; $i -lt 4; $i++) {
        Add-AnimGroup $s5 $m5 @("#s5-gt-$i","#s5-gtt-$i") $FX_WIPE (0.98 + $i * 0.08) 0.36 ([ref]$f5) $DIR_FROM_LEFT
    }
    Add-AnimGroup $s5 $m5 @('#s5-pkpi','#s5-pkpit') $FX_FADE 1.24 0.36 ([ref]$f5)
    for ($i = 0; $i -lt 3; $i++) {
        Add-AnimGroup $s5 $m5 @("#s5-p-$i","#s5-pc-$i","#s5-pn-$i") $FX_ASCEND (1.28 + $i * 0.08) 0.42 ([ref]$f5)
    }
    Add-AnimGroup $s5 $m5 @('#s5-cl') $FX_ASCEND 1.48 0.44 ([ref]$f5)
    Add-AnimGroup $s5 $m5 @('#s5-lv','#s5-vd') $FX_ZOOM 1.56 0.40 ([ref]$f5)
    Add-AnimGroup $s5 $m5 @('#s5-ft','#s5-pg') $FX_FADE 1.62 0.30 ([ref]$f5)

    $pres.Save()

    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $sl = $pres.Slides.Item($i)
        Write-Output ("Slide $i : " + $sl.TimeLine.MainSequence.Count + " effects | entryEffect=" + $sl.SlideShowTransition.EntryEffect)
    }
}
finally {
    $pres.Close()
    $pp.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp) | Out-Null
}
