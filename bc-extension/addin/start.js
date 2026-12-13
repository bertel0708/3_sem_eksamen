// Startscript til control add-in'en "BisView Gauge".
// BC kalder Render(json). Knapper i måleren sender events tilbage til AL.
(function () {
    var root = document.getElementById('controlAddIn');
    try { window.BisViewLogo = Microsoft.Dynamics.NAV.GetImageResource('addin/bisview-logo.png'); } catch (e) { }
    function kald(navn, args) {
        Microsoft.Dynamics.NAV.InvokeExtensibilityMethod(navn, args || []);
    }
    var on = {
        HentScore: function () { kald('HentScore'); },
        VisOrdrer: function () { kald('VisOrdrer'); },
        Kontakt: function () { kald('Kontakt'); },
        VariantChanged: function (v) { kald('VariantChanged', [v]); },
        Rendered: function (el) {
            // Tilpas højden på FactBoxen til indholdet
            try { window.frameElement.style.height = (el.scrollHeight + 8) + 'px'; } catch (e) { }
        }
    };
    window.Render = function (json) {
        window.BisViewGauge.render(root, JSON.parse(json), on);
    };
    kald('Ready');
})();
