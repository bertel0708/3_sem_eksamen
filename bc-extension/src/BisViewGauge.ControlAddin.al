controladdin "BisView Gauge"
{
    // Risikomåleren (HTML/CSS/JS). Samme gauge.js/gauge.css som i prototypen.
    Scripts = 'addin/gauge.js';
    StartupScript = 'addin/start.js';
    StyleSheets = 'addin/gauge.css';
    Images = 'addin/bisview-logo.png';

    RequestedHeight = 620;
    MinimumHeight = 260;
    VerticalStretch = true;
    VerticalShrink = true;
    HorizontalStretch = true;
    HorizontalShrink = true;

    procedure Render(Data: Text);

    event Ready();
    event HentScore();
    event VisOrdrer();
    event Kontakt();
    event VariantChanged(Variant: Text);
}
