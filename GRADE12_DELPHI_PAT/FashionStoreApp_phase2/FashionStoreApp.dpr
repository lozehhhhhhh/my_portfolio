program FashionStoreApp;

uses
  Vcl.Forms,
  Vcl.Controls,
  uDataModule in 'uDataModule.pas' {dmMain: TDataModule},
  uSizeOption in 'uSizeOption.pas',
  uItem in 'uItem.pas',
  uUser in 'uUser.pas',
  uLogin in 'uLogin.pas' {frmLogin},
  uMain in 'uMain.pas' {frmMain},
  uCart in 'uCart.pas' {frmCart},
  uCheckout in 'uCheckout.pas' {frmCheckout},
  uAdmin in 'uAdmin.pas' {frmAdmin},
  uAboutUs in 'uAboutUs.pas' {frmAboutUs};

{$R *.res}

begin
  Application.Initialize;
  Application.MainFormOnTaskbar := True;
  Application.Title := 'Crown Collective';

  Application.CreateForm(TdmMain, dmMain);
  Application.CreateForm(TfrmMain, frmMain);
  Application.CreateForm(TfrmLogin, frmLogin);
  Application.CreateForm(TfrmCart, frmCart);
  Application.CreateForm(TfrmCheckout, frmCheckout);
  Application.CreateForm(TfrmAdmin, frmAdmin);
  Application.CreateForm(TfrmAboutUs, frmAboutUs);

  // The login form is shown first, as a modal dialog. frmMain (the real
  // main form) only appears, and the app only keeps running, if login
  // succeeds - otherwise the program just closes here.
  if frmLogin.ShowModal = mrOk then
    Application.Run;
end.
