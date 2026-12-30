unit uAboutUs;

interface

uses
  Winapi.Windows, Winapi.Messages, System.SysUtils, System.Variants,
  System.Classes, Vcl.Graphics, Vcl.Controls, Vcl.Forms, Vcl.Dialogs,
  Vcl.StdCtrls, Vcl.ExtCtrls;

type
  TfrmAboutUs = class(TForm)
    pnlTop: TPanel;
    lblTitle: TLabel;
    memAbout: TMemo;
    btnClose: TButton;
  end;

var
  frmAboutUs: TfrmAboutUs;

implementation

{$R *.dfm}

end.
